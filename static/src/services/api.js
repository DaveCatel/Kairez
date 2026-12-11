export async function api(url, method = 'GET', body) {
    const opt = { method, credentials: 'same-origin', headers: {} };
    if (body instanceof FormData)
        opt.body = body;
    else if (body !== undefined) {
        opt.headers['Content-Type'] = 'application/json';
        opt.body = JSON.stringify(body);
    }
    const c = new AbortController();
    opt.signal = c.signal;
    const t = setTimeout(() => c.abort(), method === 'GET' ? 8000 : body instanceof FormData ? 90000 : 30000);
    try {
        const r = await fetch(url, opt);
        if (!r.ok) {
            let j;
            try {
                j = await r.json();
            }
            catch { }
            throw Error(typeof j?.detail === 'string' ? j.detail : `Request failed (${r.status})`);
        }
        return await r.json();
    }
    catch(e) { if(e.name === "AbortError") throw Error("Request timed out. Check your connection and verify whether the action was recorded before retrying."); throw e; }
    finally {
        clearTimeout(t);
    }
}
export const modes = { welcome: 'Welcome', quiz: 'Royal Arena', leaderboard: 'Leaderboard', poll: 'Two Hearts, One Mind', blessings: 'Royal Blessing Wall', draw: 'Royal Fortune Wheel', video: 'A Story Written by Grace', photos: 'Royal Portrait Challenge', mosaic: 'One Love, Many Faces', blank: 'Blackout' };
export const categories = ['The Joyful Table', 'The Creative Heart', 'Elegance in Unity', 'The Joy of Celebration'];
export const brandingFields = ['name', 'couple_first', 'couple_second', 'subtitle', 'theme', 'tagline', 'date', 'date_display', 'welcome_message'];
export const formData = e => new FormData(e.currentTarget);
export const objectForm = e => Object.fromEntries(formData(e));
export function questionData(f) { return { ...f, choices: f.choices.split('\n').map(x => x.trim()).filter(Boolean), correct: f.kind === 'quiz' ? Number(f.correct) - 1 : null, points: Number(f.points), duration: Number(f.duration) }; }
export function downloadCsv(rows) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['table,code\n' + rows.map(r => `${r.label},${r.code}`).join('\n')], { type: 'text/csv' })); a.download = 'PRIVATE-table-codes.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); }
export async function compressPhoto(file) { if (!file?.size)
    throw Error('Choose a photo first.'); if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type))
    throw Error('Use JPEG, PNG or WebP.'); if (file.size > 25 * 1024 * 1024)
    throw Error('Choose an image under 25 MB.'); let bitmap; try {
    bitmap = await createImageBitmap(file);
    const scale = Math.min(1, 1600 / Math.max(bitmap.width, bitmap.height)), c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(bitmap.width * scale));
    c.height = Math.max(1, Math.round(bitmap.height * scale));
    const ctx = c.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.drawImage(bitmap, 0, 0, c.width, c.height);
    const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .8));
    if (blob && blob.size <= 8 * 1024 * 1024)
        return blob;
}
catch { }
finally {
    bitmap?.close();
} if (file.size <= 8 * 1024 * 1024)
    return file; throw Error('Use a smaller JPEG.'); }
