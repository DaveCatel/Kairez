import { el, div, card, link, Page } from '../../components/ui.js';
import { floral, isMenu } from '../../components/Invitation.js';
import { api } from '../../services/api.js';
const tiles = [['/play', 'The Royal Arena', 'Compete with your table', 'royal-arena'], ['/vote', 'Two Hearts, One Mind', 'Predict the couple’s answers', 'two-hearts'], ['/blessings', 'Royal Blessing Wall', 'Share a prayer or message', 'blessing'], ['/fortune', 'Royal Fortune Wheel', 'Follow the live draw on the LED', 'fortune'], ['/story', 'A Story Written by Grace', 'Enjoy the premiere on the LED', 'story'], ['/photos', 'Royal Portrait Challenge', 'Capture joyful memories', 'portrait'], ['/mosaic', 'One Love, Many Faces', 'Contribute to our portrait', 'faces'], ['/leaderboard', 'Leaderboard', 'See published team scores', 'trophy']];

const photos = {
    couple: 'https://picsum.photos/seed/wedding-couple/500/660',
    games: Object.fromEntries(tiles.map(([, , , seed]) => [seed, 'https://picsum.photos/seed/' + seed + '/400/300']))
};
function photograph(url, props = {}) {
    return el('img', { key: url, src: url, alt: '', loading: 'lazy',
        onError: event => { event.currentTarget.hidden = true; }, ...props });
}
export class Home extends Page {
    componentDidMount() {
        super.componentDidMount();
        if (isMenu()) this.load('/api/event/state');
    }
    render() {
        const b = this.props.b;
        if (isMenu()) return this.wrap(
            div('eyebrow', this.state.data?.team?.label || 'The Royal Reception'),
            el('h1', null, 'Choose a Game'), floral('divider', 'divider'),
            div('games-grid', tiles.map(([url, title, description, seed], index) =>
                link(url, [
                    div('tile-photo', photograph(photos.games[seed])),
                    div('tile-copy', el('span', {className:'tile-number'}, String(index + 1).padStart(2, '0')),
                        el('h2', null, title), el('p', null, description), floral('corner', 'sprig'))
                ], { key: url, className: 'game-card' }))),
            el('p', {className:'menu-note'}, 'No installation needed. Participation is voluntary.'));
        const portrait = b.background_revision ? '/api/wedding/background?v=' + b.background_revision : photos.couple;
        const welcome = b.welcome_message === 'Welcome to the celebration. Join your table, share a blessing and help create a lasting memory.'
            ? 'Welcome to the Royal Reception. Take your seat, take out your phone, and join the games.' : b.welcome_message;
        return this.wrap(el('section', {className:'invitation-front'},
            div('eyebrow proclamation', 'By Divine Decree & Royal Proclamation'),
            div('arch', div('portrait', el('span', null, 'Photo of the couple'), photograph(portrait, {style:{objectPosition:b.background_position}}))),
            el('h1', null, b.couple_first + ' & ' + b.couple_second),
            div('date-line', b.date_display + ' · Buea'),
            el('p', {className:'welcome'}, welcome),
            link('/?view=games', 'Play the Games', {className:'button'}),
            link('/blessings', 'Leave a Wish', {className:'button secondary'})));
    }
}
export class Help extends Page {
    render() {return this.wrap(el('h1', null, 'Your guide to KAIREZ'), floral('divider', 'divider'), el('p', null, 'The reception experience is separate from your personal Royal Pass.'),
      card(el('h2', null, 'Join the celebration'), el('ol', {className:'help-list'}, ['Connect to the wedding Wi-Fi or approved network. Scan the KAIREZ experience QR code.','For the Royal Arena and compatibility votes, select one captain per table. The captain enters the private table code supplied by event staff.','When the MC opens a question, agree on one answer and tap it before the timer ends. The first accepted answer is final.','Use the Blessing Wall to send a private or public message. Public messages appear only after approval.','Upload a photo only with permission from everyone pictured. Choose your display and mosaic consent. Official challenge entries require a table captain.','Watch the LED for draws, the film, awards and the final mosaic.'].map(t=>el('li',{key:t},t)))),
      card(el('h2',null,'Need assistance?'),el('p',null,'Keep the same browser and do not clear its cookies during the event. If your connection drops, reconnect and reload. If a captain loses access, ask the Technology Department to reset that table. Never share the private code publicly.'),link('/','Return to activities',{className:'button'})));}
}
