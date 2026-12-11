import { el, div, card, link, Page } from '../../components/ui.js';
import { floral, isMenu } from '../../components/Invitation.js';
import photo01 from '../../assets/led/01.jpeg';
import photo02 from '../../assets/led/02.jpeg';
import photo03 from '../../assets/led/03.jpeg';
import photo05 from '../../assets/led/05.jpeg';
import photo06 from '../../assets/led/06.jpeg';

const tiles = [
    ['/play', 'The Royal Arena', 'Compete with your table', photo01, '44%'],
    ['/vote', 'Two Hearts, One Mind', 'Predict the couple’s answers', photo03, '15%'],
    ['/blessings', 'Royal Blessing Wall', 'Share a prayer or message', photo06, '39%'],
    ['/fortune', 'Royal Fortune Wheel', 'Follow the live draw on the LED', photo05, '31%'],
    ['/story', 'A Story Written by Grace', 'Enjoy the premiere on the LED', photo02, '45%'],
    ['/photos', 'Royal Portrait Challenge', 'Capture joyful memories', photo06, '35%'],
    ['/mosaic', 'One Love, Many Faces', 'Contribute to our portrait', photo01, '50%'],
    ['/leaderboard', 'Leaderboard', 'See published team scores', photo05, '38%']
];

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
            div('games-grid', tiles.map(([url, title, description, photo, position], index) =>
                link(url, [
                    div('tile-photo', el('img', { src: photo, alt: '', loading: 'lazy', style: { objectPosition: 'center ' + position } })),
                    div('tile-copy',
                        el('h2', null, el('span', {className:'tile-number'}, String(index + 1).padStart(2, '0')), '\u00a0', title), el('p', null, description), floral('corner', 'sprig'))
                ], { key: url, className: 'game-card' }))),
            el('p', {className:'menu-note'}, 'No installation needed. Participation is voluntary.'));
        const welcome = b.welcome_message === 'Welcome to the celebration. Join your table, share a blessing and help create a lasting memory.'
            ? 'Welcome to the Royal Reception. Take your seat, take out your phone, and join the games.' : b.welcome_message;
        return this.wrap(el('section', {className:'invitation-front'},
            div('eyebrow proclamation', 'By Divine Decree & Royal Proclamation'),
            el('h1', null, b.couple_first + ' & ' + b.couple_second),
            div('date-line', b.date_display + ' · Buea'),
            el('p', {className:'welcome'}, welcome),
            link('/?view=games', 'Play the Games', {className:'button'}),
            link('/blessings', 'Leave a Wish', {className:'button secondary'})));
    }
}
export class Help extends Page {
    render() {return this.wrap(el('h1', null, 'Your guide to KAREZ'), floral('divider', 'divider'), el('p', null, 'The reception experience is separate from your personal Royal Pass.'),
      card(el('h2', null, 'Join the celebration'), el('ol', {className:'help-list'}, ['Connect to the wedding Wi-Fi or approved network. Scan the KAREZ experience QR code.','For the Royal Arena and compatibility votes, select one captain per table. The captain enters the private table code supplied by event staff.','When the MC opens a question, agree on one answer and tap it before the timer ends. The first accepted answer is final.','Use the Blessing Wall to send a private or public message. Public messages appear only after approval.','Upload a photo only with permission from everyone pictured. Choose your display and mosaic consent. Official challenge entries require a table captain.','Watch the LED for draws, the film, awards and the final mosaic.'].map(t=>el('li',{key:t},t)))),
      card(el('h2',null,'Need assistance?'),el('p',null,'Keep the same browser and do not clear its cookies during the event. If your connection drops, reconnect and reload. If a captain loses access, ask the Technology Department to reset that table. Never share the private code publicly.'),link('/','Return to activities',{className:'button'})));}
}
