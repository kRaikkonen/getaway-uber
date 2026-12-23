// lite: phones and tablets (iPhone 15 is the target); high: desktops; ultra: ?q=ultra.
const q = new URLSearchParams(typeof location === 'undefined' ? '' : location.search);
const nav: any = typeof navigator === 'undefined' ? { userAgent: '', platform: '', maxTouchPoints: 0 } : navigator;
const ios = /iPhone|iPad|iPod/.test(nav.userAgent) || (nav.platform === 'MacIntel' && nav.maxTouchPoints > 1);
const touch = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches;
export type Quality = 'lite' | 'high' | 'ultra';
export const QUALITY: Quality = (q.get('q') as Quality) ?? (ios || touch || q.has('lite') ? 'lite' : 'high');
export const LITE = QUALITY === 'lite';
export const by = <T>(lite: T, high: T, ultra: T = high): T => (QUALITY === 'lite' ? lite : QUALITY === 'high' ? high : ultra);
