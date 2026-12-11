import React from 'react';

const h = React.createElement;
const svg = (tag, props, ...children) => h(tag, props, ...children);
const outline = { fill: 'none', stroke: 'currentColor', strokeWidth: 1, strokeLinecap: 'round', strokeLinejoin: 'round' };
const vine = 'M0 7 Q7.5 3 15 7 T30 7 T45 7 T60 7 M13 6 Q16 0 22 2 Q20 7 13 6 Z M40 8 Q43 13 49 11 Q46 7 40 8 Z';
const leaves = [
    'M13 31 Q3 27 7 17 Q14 21 13 31Z', 'M32 13 Q34 3 45 6 Q41 13 32 13Z',
    'M53 5 Q58 -1 67 3 Q61 10 53 5Z', 'M82 4 Q89 11 98 7 Q91 1 82 4Z',
    'M5 53 Q-1 49 3 39 Q9 46 5 53Z', 'M5 84 Q12 77 20 83 Q14 90 5 84Z'
];
export function Sprite() {
    return svg('svg', { width: 0, height: 0, style: { position: 'absolute' }, 'aria-hidden': true },
        svg('defs', null,
            svg('g', { id: 'rose', ...outline },
                svg('path', { d: 'M-2 -6 Q2 -11 6 -6 Q12 -5 10 1 Q12 7 5 9 Q0 13 -5 8 Q-12 6 -9 0 Q-10 -6 -2 -6Z M-5 -3 Q-1 -7 4 -4 Q8 -1 5 3 Q3 7 -2 5 Q-6 4 -5 0 Q-5 -3 -1 -3 Q3 -3 3 0 Q3 3 0 2 M-8 2 Q-4 2 -2 6 M4 -5 Q5 -1 9 0' })),
            svg('symbol', { id: 'corner', viewBox: '0 0 120 120' }, svg('g', outline,
                svg('path', { d: 'M4 120 C4 62 6 30 24 14 C39 5 68 4 120 4 M11 51 Q15 39 22 36 M46 11 Q39 15 38 21' }),
                svg('use', { href: '#rose', transform: 'translate(23 23) rotate(-18)' }),
                ...leaves.map(d => svg('path', { key: d, d })),
                svg('ellipse', { cx: 23, cy: 35, rx: 2.5, ry: 1.8 }), svg('ellipse', { cx: 38, cy: 22, rx: 1.8, ry: 2.5 }))),
            svg('pattern', { id: 'vine-x', width: 60, height: 14, patternUnits: 'userSpaceOnUse' }, svg('path', { ...outline, d: vine })),
            svg('pattern', { id: 'vine-y', width: 14, height: 60, patternUnits: 'userSpaceOnUse' }, svg('path', { ...outline, d: vine, transform: 'translate(14 0) rotate(90)' })),
            svg('symbol', { id: 'divider', viewBox: '0 0 160 20' }, svg('g', outline,
                svg('path', { d: 'M1 10H54 Q65 10 74 12 M86 9 Q97 10 107 10 H159 M61 10 Q64 3 72 5 Q68 11 61 10Z M89 11 Q96 10 99 16 Q92 17 89 11Z' }),
                svg('use', { href: '#rose', transform: 'translate(80 10) scale(.58)' }))),
            svg('clipPath', { id: 'wave', clipPathUnits: 'objectBoundingBox' }, svg('path', { d: 'M0,.14 C.08,0 .17,.22 .25,.1 S.42,0 .5,.1 S.67,.22 .75,.08 S.92,0 1,.14 L1,.86 C.92,1 .83,.78 .75,.92 S.58,1 .5,.9 S.33,.78 .25,.92 S.08,1 0,.86 Z' }))));
}
export function floral(id, cls) {
    return svg('svg', { className: 'floral ' + cls, 'aria-hidden': true, focusable: false }, svg('use', { href: '#' + id }));
}
export function Frame({ full }) {
    return h('div', { className: full ? 'vine-frame' : 'inner-vines', 'aria-hidden': true },
        ...(full ? ['tl','tr','bl','br'] : ['tr','bl']).map(pos => h('span', { key: pos }, floral('corner', 'corner ' + pos))),
        ...(full ? ['top','bottom','left','right'].map((side, i) => svg('svg', { key: side, className: 'edge ' + side },
            svg('rect', { width: '100%', height: '100%', fill: 'url(#vine-' + (i < 2 ? 'x' : 'y') + ')' }))) : []));
}
export function GuestShell({ b, path, children }) {
    const home = path === '/';
    const landing = home && !isMenu();
    return h('main', { className: 'invitation' + (landing ? ' landing' : '') },
        h(Sprite), h(Frame, { full: landing }),
        h('div', { className: 'invitation-content' },
            !landing && h('nav', { className: 'guest-nav' }, h('a', { href: home || path === '/blessings' ? '/' : '/?view=games' },
                home || path === '/blessings' ? '‹  Reception' : '‹  Games'), h('a', { href: '/help' }, 'Guest guide')),
            children, b.demo && h('footer', null, 'Rehearsal · Sample content')));
}
export function isMenu() { return new URLSearchParams(location.search).get('view') === 'games'; }

