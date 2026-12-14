export const prerender = false

import type { APIRoute } from 'astro'
import { clientIp, overLimit } from '../../lib/rate-limit'

const MAX_TEXT = 80
const MAX_NOTES = 50
const MAX_SESSION = 64
const PINS = ['pin_red', 'pin_yellow', 'pin_black']
const SPRITE_RE = /^[A-Za-z0-9_-]{1,40}\.png$/

function clamp(n: number, min: number, max: number): number {
	return Math.min(max, Math.max(min, n))
}

function getRedis() {
	const url = (import.meta.env.UPSTASH_REDIS_REST_URL ?? process.env.UPSTASH_REDIS_REST_URL
		?? import.meta.env.KV_REST_API_URL ?? process.env.KV_REST_API_URL ?? '').replace(/\/$/, '')
	const token = import.meta.env.UPSTASH_REDIS_REST_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN
		?? import.meta.env.KV_REST_API_TOKEN ?? process.env.KV_REST_API_TOKEN ?? ''
	return { url, token }
}

async function redisCmd(url: string, token: string, cmd: string[]): Promise<unknown> {
	const res = await fetch(`${url}`, {
		method: 'POST',
		headers: {
			Authorization: `Bearer ${token}`,
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(cmd),
	})
	if (!res.ok) throw new Error(`Upstash ${res.status}`)
	const json = await res.json() as { result: unknown }
	return json.result
}

const KEY = 'pinboard:notes'
const headers = { 'Content-Type': 'application/json' }

// GET — return all notes; a note's session id goes only to the session that wrote it
export const GET: APIRoute = async ({ request }) => {
	const { url, token } = getRedis()
	if (!url || !token) {
		return new Response(JSON.stringify({ notes: [] }), { headers })
	}
	try {
		const raw = await redisCmd(url, token, ['LRANGE', KEY, '0', '-1']) as string[]
		const caller = request.headers.get('x-cork-session') || ''
		const notes = (raw || []).map((s: string) => {
			try { return JSON.parse(s) } catch { return null }
		}).filter(Boolean).map((n: Record<string, unknown>) => {
			if (caller && n.sessionId === caller) return n
			const { sessionId: _hidden, ...rest } = n
			return rest
		})
		return new Response(JSON.stringify({ notes }), {
			headers: { ...headers, 'Cache-Control': 'no-store' },
		})
	} catch (err) {
		console.error('[pinboard] GET error:', err)
		return new Response(JSON.stringify({ notes: [] }), { headers })
	}
}

// POST — add a note
export const POST: APIRoute = async ({ request }) => {
	const { url, token } = getRedis()
	if (!url || !token) {
		return new Response(JSON.stringify({ ok: false, error: 'Not configured' }), { status: 500, headers })
	}

	let body: Record<string, unknown>
	try {
		body = await request.json() as Record<string, unknown>
	} catch {
		return new Response(JSON.stringify({ ok: false, error: 'Invalid JSON' }), { status: 400, headers })
	}

	const text = (typeof body.text === 'string' ? body.text : '').trim()
	const sprite = typeof body.sprite === 'string' && SPRITE_RE.test(body.sprite) ? body.sprite : 'note_plain_cream.png'
	const pin = typeof body.pin === 'string' && PINS.includes(body.pin) ? body.pin : 'pin_red'
	const x = typeof body.x === 'number' && Number.isFinite(body.x) ? clamp(body.x, 0, 100) : 50
	const y = typeof body.y === 'number' && Number.isFinite(body.y) ? clamp(body.y, 0, 2000) : 50
	const tilt = typeof body.tilt === 'number' && Number.isFinite(body.tilt) ? clamp(body.tilt, -45, 45) : 0
	const sessionId = typeof body.sessionId === 'string' ? body.sessionId : ''

	if (!text || text.length > MAX_TEXT) {
		return new Response(JSON.stringify({ ok: false, error: `Text required (max ${MAX_TEXT} chars)` }), { status: 400, headers })
	}
	if (!sessionId || sessionId.length > MAX_SESSION) {
		return new Response(JSON.stringify({ ok: false, error: 'Missing session' }), { status: 400, headers })
	}
	if (await overLimit('pinboard', clientIp(request), 60, 3600)) {
		return new Response(JSON.stringify({ ok: false, error: 'Too many notes for now. Try again later.' }), { status: 429, headers })
	}

	const note = {
		id: crypto.randomUUID(),
		text,
		sprite,
		pin,
		x,
		y,
		tilt,
		sessionId,
		ts: Date.now(),
	}

	try {
		// Cap total notes
		const len = await redisCmd(url, token, ['LLEN', KEY]) as number
		if (len >= MAX_NOTES) {
			// Remove oldest
			await redisCmd(url, token, ['RPOP', KEY])
		}
		await redisCmd(url, token, ['LPUSH', KEY, JSON.stringify(note)])
		return new Response(JSON.stringify({ ok: true, note }), { headers })
	} catch (err) {
		console.error('[pinboard] POST error:', err)
		return new Response(JSON.stringify({ ok: false, error: 'Failed to save' }), { status: 500, headers })
	}
}

// DELETE — remove own note by id
export const DELETE: APIRoute = async ({ request }) => {
	const { url, token } = getRedis()
	if (!url || !token) {
		return new Response(JSON.stringify({ ok: false, error: 'Not configured' }), { status: 500, headers })
	}

	let body: Record<string, unknown>
	try {
		body = await request.json() as Record<string, unknown>
	} catch {
		return new Response(JSON.stringify({ ok: false, error: 'Invalid JSON' }), { status: 400, headers })
	}

	const noteId = typeof body.id === 'string' ? body.id : ''
	const sessionId = typeof body.sessionId === 'string' ? body.sessionId : ''

	if (!noteId || !sessionId) {
		return new Response(JSON.stringify({ ok: false, error: 'Missing id or session' }), { status: 400, headers })
	}

	try {
		// Get all notes, find the one matching id + sessionId, remove it
		const raw = await redisCmd(url, token, ['LRANGE', KEY, '0', '-1']) as string[]
		const target = (raw || []).find((s: string) => {
			try {
				const n = JSON.parse(s)
				return n.id === noteId && n.sessionId === sessionId
			} catch { return false }
		})

		if (!target) {
			return new Response(JSON.stringify({ ok: false, error: 'Note not found or not yours' }), { status: 403, headers })
		}

		await redisCmd(url, token, ['LREM', KEY, '1', target])
		return new Response(JSON.stringify({ ok: true }), { headers })
	} catch (err) {
		console.error('[pinboard] DELETE error:', err)
		return new Response(JSON.stringify({ ok: false, error: 'Failed to delete' }), { status: 500, headers })
	}
}

// PATCH — reposition own note
export const PATCH: APIRoute = async ({ request }) => {
	const { url, token } = getRedis()
	if (!url || !token) {
		return new Response(JSON.stringify({ ok: false, error: 'Not configured' }), { status: 500, headers })
	}

	let body: Record<string, unknown>
	try {
		body = await request.json() as Record<string, unknown>
	} catch {
		return new Response(JSON.stringify({ ok: false, error: 'Invalid JSON' }), { status: 400, headers })
	}

	const noteId = typeof body.id === 'string' ? body.id : ''
	const sessionId = typeof body.sessionId === 'string' ? body.sessionId : ''
	const newX = typeof body.x === 'number' && Number.isFinite(body.x) ? clamp(body.x, 0, 100) : null
	const newY = typeof body.y === 'number' && Number.isFinite(body.y) ? clamp(body.y, 0, 2000) : null

	if (!noteId || !sessionId || newX === null || newY === null) {
		return new Response(JSON.stringify({ ok: false, error: 'Missing fields' }), { status: 400, headers })
	}

	try {
		const raw = await redisCmd(url, token, ['LRANGE', KEY, '0', '-1']) as string[]
		const target = (raw || []).find((s: string) => {
			try {
				const n = JSON.parse(s)
				return n.id === noteId && n.sessionId === sessionId
			} catch { return false }
		})

		if (!target) {
			return new Response(JSON.stringify({ ok: false, error: 'Note not found or not yours' }), { status: 403, headers })
		}

		const note = JSON.parse(target)
		note.x = newX
		note.y = newY

		// Remove old, push updated
		await redisCmd(url, token, ['LREM', KEY, '1', target])
		await redisCmd(url, token, ['LPUSH', KEY, JSON.stringify(note)])
		return new Response(JSON.stringify({ ok: true }), { headers })
	} catch (err) {
		console.error('[pinboard] PATCH error:', err)
		return new Response(JSON.stringify({ ok: false, error: 'Failed to update' }), { status: 500, headers })
	}
}
