import { Page, el, div } from '../../components/ui.js';
import { api } from '../../services/api.js';
export class LivePage extends Page {
    componentDidMount() { super.componentDidMount(); this.startPoll(() => this.reload(), 1200); this.clock=setInterval(()=>this.safe({tick:Date.now()}),1000); }
    async reload() { const s = await api('/api/event/state'); this.safe({ data: s, last:Date.now(), offset: s.server_time - Date.now() / 1000, error: '' }); }
    fresh(){return !!this.state.last && Date.now()-this.state.last<=5000 && !this.state.error;}
    wrap(...content){const fresh=this.fresh();return super.wrap(div('connection-note '+(fresh?'':'stale'),el('span',{className:'connection-dot','aria-hidden':'true'}),el('span',{role:'status'},fresh?'Connected to the wedding':'Connecting or signal interrupted — check your network.')), ...content);}
}
