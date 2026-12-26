"""Provision local pilot accounts without putting passwords in command history."""
import argparse,getpass,sqlite3
from pathlib import Path
from auth import Accounts,ROLES
from server import Store,ROOT

def read_password():
    first=getpass.getpass('Nova lozinka (15-128 znakova): ')
    if first!=getpass.getpass('Ponovi lozinku: '):raise ValueError('Lozinke se ne podudaraju.')
    return first
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,default=ROOT/'data'/'pharma-evidence.sqlite3')
    sub=parser.add_subparsers(dest='command',required=True)
    add=sub.add_parser('add');add.add_argument('username');add.add_argument('--name',required=True);add.add_argument('--role',choices=ROLES,required=True)
    reset=sub.add_parser('password');reset.add_argument('username')
    disable=sub.add_parser('disable');disable.add_argument('username')
    sub.add_parser('list')
    revoke=sub.add_parser('revoke-sessions',help='Revoke all saved sessions in this database')
    revoke.add_argument('--all',action='store_true',required=True,help='Explicitly select every saved session')
    args=parser.parse_args()
    if args.command=='revoke-sessions' and not args.db.is_file():parser.error('Za opoziv sesija izaberi postojeću bazu sa --db PATH.')
    args.db.parent.mkdir(parents=True,exist_ok=True);store=Store(args.db)
    try:
        accounts=Accounts(store)
        if args.command=='add':
            user=accounts.create_user(args.username,args.name,args.role,read_password());print('Kreiran nalog: '+user['username']+' / '+user['role'])
        elif args.command=='password':accounts.set_password(args.username,read_password());print('Lozinka promenjena; prethodne sesije su opozvane.')
        elif args.command=='disable':accounts.disable(args.username);print('Nalog deaktiviran; sesije su opozvane.')
        elif args.command=='revoke-sessions':print('Opozvane sesije: '+str(accounts.revoke_all_sessions()))
        else:
            for user in accounts.list_users():print(f"{user['username']} | {user['display_name']} | {user['role']} | {'aktivan' if user['active'] else 'neaktivan'}")
    except (ValueError,sqlite3.IntegrityError) as ex:parser.exit(1,str(ex)+'\n')
    finally:store.close()
if __name__=='__main__':main()
