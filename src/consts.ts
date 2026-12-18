// Place any global data in this file.
// You can import this data from anywhere in your site by using the `import` keyword.

export const SITE_TITLE = 'The Ensemble Edit'
export const SITE_DESCRIPTION =
	'Where disciplines converge and ideas diverge'

export const SITE_BASE = ''

export const TRACKS = [
	{ slug: 'phd-tips', label: 'PhD Tips' },
	{ slug: 'discussion', label: 'Discussion' },
	{ slug: 'events', label: 'Events' },
	{ slug: 'research', label: 'Research' },
] as const

// Homepage "Latest" row: a post listed here gives its place to another post (slug: slug).
export const HOME_LATEST_SWAPS: Record<string, string> = {
	'ai-build-day-the-second-ecosystem-event': 'earth-day-flash-talks',
}

// Homepage hero: true swaps the grass for snow, adds falling snow and a flying Santa, and puts
// Santa hats on the characters (files in public/parallax/christmas and public/avatars/christmas).
export const CHRISTMAS_HERO = true

export const WebsiteLinks = [
	{
		name: 'Home',
		url: '',
	},
	{
		name: 'Blog',
		url: 'blog',
	},
	{
		name: 'Agenda',
		url: 'agenda',
	},
	{
		name: 'The Ensemble',
		url: 'authors',
	},
	{
		name: 'About',
		url: 'about',
	},
	{
		name: 'Contribute',
		url: 'submit',
	},
	{
		name: 'Subscribe',
		url: '#subscribe',
	},
]
