import { h, el, card, Page, Ranking } from '../../components/ui.js';
import { floral } from '../../components/Invitation.js';
import { api } from '../../services/api.js';
export class Leaderboard extends Page {
    componentDidMount() { super.componentDidMount(); this.startPoll(() => this.load('/api/quiz/leaderboard'), 2500); }
    render() { return this.wrap(el('h1', null, 'Royal Arena Rankings'), floral('divider', 'divider'), card(h(Ranking, { rows: this.state.data || [] }))); }
}
