"""Provision local pilot accounts without putting passwords in command history."""
import argparse,getpass,sqlite3
from contextlib import closing
from pathlib import Path
from auth import Accounts,ROLES
from server import Store,ROOT

def read_password():
    first=getpass.getpass('Nova lozinka (15-128 znakova): ')
    if first!=getpass.getpass('Ponovi lozinku: '):raise ValueError('Lozinke se ne podudaraju.')
    return first

def require_pilot_database(path):
    """Read-only compatibility check before revocation can initialize Store."""
    required={
      'documents':{'id','payload'},'revisions':{'document_id','version','payload'},'audit':{'id','payload'},
      'auth_users':{'id','username','display_name','role','password_hash','active'},
      'auth_sessions':{'token_hash','user_id','csrf','created','last_seen'}}
    with closing(sqlite3.connect(path.resolve(strict=True).as_uri()+'?mode=ro',uri=True)) as db:
        tables={row[0] for row in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
        if not required.keys()<=tables:raise ValueError('Incompatible database')
        for table,columns in required.items():
            # Identifiers come only from the fixed schema above, never from input.
            present={row[1] for row in db.execute('PRAGMA main.table_info('+table+')')}
            if not columns<=present:raise ValueError('Incompatible columns')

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
    if args.command=='revoke-sessions':
        if not args.db.is_file():parser.error('Za opoziv sesija izaberi postojeću bazu sa --db PATH.')
        try:require_pilot_database(args.db)
        except (OSError,sqlite3.Error,ValueError):parser.error('Opoziv zahteva čitljivu bazu sa očekivanim Pharma Evidence tabelama i kolonama. Proveri --db PATH.')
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
