import { el, div, card, link, Page } from '../../components/ui.js';
import React from 'react';

const tiles = [['/play', 'The Royal Arena', 'Compete with your table', '✦'], ['/vote', 'Two Hearts, One Mind', 'Predict the couple’s answers', '♡'], ['/blessings', 'Royal Blessing Wall', 'Share a prayer or message', '✧'], ['/fortune', 'Royal Fortune Wheel', 'Follow the live draw on the LED', '✺'], ['/story', 'A Story Written by Grace', 'Enjoy the premiere on the LED', '▷'], ['/photos', 'Royal Portrait Challenge', 'Capture joyful memories', '▣'], ['/mosaic', 'One Love, Many Faces', 'Contribute to our portrait', '▦'], ['/leaderboard', 'Leaderboard', 'See published team scores', '♜']];
export class Home extends Page {
    activityGrid = React.createRef();

    componentDidMount() {
        super.componentDidMount();
        if (!window.IntersectionObserver) return;
        this.tileObserver = new IntersectionObserver(entries => {
            for (const entry of entries) {
                if (!entry.isIntersecting) continue;
                entry.target.classList.add('activity-entered');
                this.tileObserver.unobserve(entry.target);
            }
        }, { threshold: 0.12 });
        for (const tile of this.activityGrid.current.children) this.tileObserver.observe(tile);
    }

    componentWillUnmount() {
        this.tileObserver?.disconnect();
        super.componentWillUnmount();
    }

    render() { const b = this.props.b; return this.wrap(el('section', { className: 'hero' }, div('crest', '♕'), div('eyebrow', b.subtitle), el('h1', null, b.name), el('h2', null, `${b.couple_first} & ${b.couple_second}`), el('p', { className: 'theme-line' }, b.theme), el('p', { className: 'muted' }, b.tagline), el('span', { className: 'date-pill' }, b.date_display), el('p', { className: 'welcome-copy' }, b.welcome_message)), div('guide-strip', el('p', null, 'Welcome, honoured guest. Join an activity below.'), link('/help', 'How to participate')), el('div', { className: 'grid activity-grid', ref: this.activityGrid }, tiles.map(([url, t, d, icon], i) => link(url, el('div', null, el('span', { className: 'num' }, String(i + 1).padStart(2, '0')), el('h3', null, t), el('span', { className: 'muted' }, d)), { key: url, className: 'card tile', style: { '--tile-icon': `'${icon}'` } }))), el('p', { className: 'muted' }, 'No installation needed. Participation is voluntary.')); }
}

export class Help extends Page {
    render() {return this.wrap(el('h1', null, 'Your guide to KAREZ'), el('p', null, 'The reception experience is separate from your personal Royal Pass.'),
      card(el('h2', null, 'Join the celebration'), el('ol', {className:'help-list'}, ['Connect to the wedding Wi-Fi or approved network. Scan the KAREZ experience QR code.','For the Royal Arena and compatibility votes, select one captain per table. The captain enters the private table code supplied by event staff.','When the MC opens a question, agree on one answer and tap it before the timer ends. The first accepted answer is final.','Use the Blessing Wall to send a private or public message. Public messages appear only after approval.','Upload a photo only with permission from everyone pictured. Choose your display and mosaic consent. Official challenge entries require a table captain.','Watch the LED for draws, the film, awards and the final mosaic.'].map(t=>el('li',{key:t},t)))),
      card(el('h2',null,'Need assistance?'),el('p',null,'Keep the same browser and do not clear its cookies during the event. If your connection drops, reconnect and reload. If a captain loses access, ask the Technology Department to reset that table. Never share the private code publicly.'),link('/','Return to activities',{className:'button'})));}
}
