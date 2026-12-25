import {escapeHtml} from './core.js';

export const ACCOUNT_ROLES={coordinator:'Koordinator','reviewer-a':'Ocenjivač A','reviewer-b':'Ocenjivač B',adjudicator:'Treći ocenjivač'};
export function accountActor(user){if(!user)return '';const suffix=` (@${user.username})`;return Array.from(user.display_name).slice(0,100-suffix.length).join('').trimEnd()+suffix;}
export function canManageAccount(user){return !user||user.role==='coordinator';}
export function accountPilotAccess(user){return user?{role:user.role,actor:accountActor(user)}:{};}
export function loginView(){
 return `<main class="login-screen"><section class="login-card"><div class="brand"><span class="brand-mark">P<span>e</span></span><div><div class="brand-name">Pharma Evidence</div><span class="brand-sub">LOKALNI ISTRAŽIVAČKI PILOT</span></div></div><span class="eyebrow">KORISNIČKI NALOG</span><h1>Prijavi se u pilot.</h1><p>Uloga naloga određuje dostupne procene i radnje. Nalog kreira administrator lokalnog servisa.</p><form id="login-form"><label>Korisničko ime<input name="username" autocomplete="username" maxlength="64" required autofocus></label><label>Lozinka<input name="password" type="password" autocomplete="current-password" maxlength="128" required></label><p id="login-error" class="form-error" role="alert"></p><button class="button primary" type="submit">Prijavi se</button></form><p class="login-hint">Sesija traje do 8 sati, uz odjavu nakon 30 minuta neaktivnosti. Lozinka i token sesije se ne čuvaju u lokalnom skladištu pregledača.</p></section></main>`;
}
export function accountSummary(user){
 const label=user?accountActor(user):'Lokalni istraživač';
 return `<div class="account-details"><strong title="${escapeHtml(label)}">${escapeHtml(label)}</strong><small>${escapeHtml(user?ACCOUNT_ROLES[user.role]:'Radni prostor bez prijave')}</small></div>`;
}
