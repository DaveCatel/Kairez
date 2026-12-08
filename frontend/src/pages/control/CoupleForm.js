import { field, select, form, submitButton } from '../../components/ui.js';
import { api } from '../../services/api.js';
export function CoupleForm({ q, b, submit }) { return form(submit, field(b.couple_first, select('groom', q.choices.map((x, i) => [i, x]), { defaultValue: q.couple?.groom ?? 0 })), field(b.couple_second, select('bride', q.choices.map((x, i) => [i, x]), { defaultValue: q.couple?.bride ?? 0 })), submitButton('Publish couple responses')); }
