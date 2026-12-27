import {escapeHtml} from './core.js';

export const ACCOUNT_ROLES={coordinator:'Coordinator','reviewer-a':'Reviewer A','reviewer-b':'Reviewer B',adjudicator:'Adjudicator'};
export function accountActor(user){if(!user)return '';const suffix=` (@${user.username})`;return Array.from(user.display_name).slice(0,100-suffix.length).join('').trimEnd()+suffix;}
export function canManageAccount(user){return !user||user.role==='coordinator';}
export function accountPilotAccess(user){return user?{role:user.role,actor:accountActor(user)}:{};}
export function loginView(){
 return `<main class="login-screen"><section class="login-card"><div class="brand"><span class="brand-mark">P<span>e</span></span><div><div class="brand-name">Pharma Evidence</div><span class="brand-sub">LOCAL RESEARCH PILOT</span></div></div><span class="eyebrow">USER ACCOUNT</span><h1>Sign in to the pilot.</h1><p>Your account role determines the available assessments and actions. Accounts are created by the local service administrator.</p><form id="login-form"><label>Username<input name="username" autocomplete="username" maxlength="64" required autofocus></label><label>Password<input name="password" type="password" autocomplete="current-password" maxlength="256" required></label><p id="login-error" class="form-error" role="alert"></p><button class="button primary" type="submit">Sign in</button></form><p class="login-hint">Sessions last up to 8 hours, with sign-out after 30 minutes of inactivity. Passwords and session tokens are not saved in browser storage.</p></section></main>`;
}
export function accountSummary(user){
 const label=user?accountActor(user):'Local researcher';
 return `<div class="account-details"><strong title="${escapeHtml(label)}">${escapeHtml(label)}</strong><small>${escapeHtml(user?ACCOUNT_ROLES[user.role]:'Workspace without sign-in')}</small></div>`;
}
