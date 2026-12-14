/**
 * Fixed-window request counter in Upstash Redis.
 *
 * overLimit('submit', ip, 5, 86400) is true once the same ip has made more
 * than 5 calls in the current day. Returns false when Redis is not configured
 * or cannot be reached, so the forms keep working without it.
 */

function getRedis(): { url: string; token: string } {
	const url = (
		import.meta.env?.UPSTASH_REDIS_REST_URL ??
		process.env.UPSTASH_REDIS_REST_URL ??
		import.meta.env?.KV_REST_API_URL ??
		process.env.KV_REST_API_URL ??
		''
	).replace(/\/$/, '')
	const token =
		import.meta.env?.UPSTASH_REDIS_REST_TOKEN ??
		process.env.UPSTASH_REDIS_REST_TOKEN ??
		import.meta.env?.KV_REST_API_TOKEN ??
		process.env.KV_REST_API_TOKEN ??
		''
	return { url, token }
}

export function clientIp(request: Request): string {
	const forwarded = request.headers.get('x-forwarded-for') || ''
	return (request.headers.get('x-real-ip') || forwarded.split(',')[0] || 'unknown').trim().slice(0, 64)
}

export async function overLimit(
	name: string,
	who: string,
	max: number,
	windowSeconds: number
): Promise<boolean> {
	const { url, token } = getRedis()
	if (!url || !token) return false

	const window = Math.floor(Date.now() / 1000 / windowSeconds)
	const key = `limit:${name}:${who}:${window}`
	try {
		const res = await fetch(`${url}/pipeline`, {
			method: 'POST',
			headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
			body: JSON.stringify([
				['INCR', key],
				['EXPIRE', key, String(windowSeconds)],
			]),
		})
		if (!res.ok) return false
		const json = (await res.json()) as Array<{ result: number }>
		return Number(json[0]?.result) > max
	} catch {
		return false
	}
}
