import argparse
from pathlib import Path
from .encoding import read_text
from .parser import parse_file
from .store import connect, insert_hand


def main():
    p = argparse.ArgumentParser(prog="om-tracker", description="Local-first PLO5 hand-history tracker")
    sub = p.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init"); init.add_argument("--db", required=True)
    imp = sub.add_parser("import"); imp.add_argument("source"); imp.add_argument("--db", required=True)
    stats = sub.add_parser("stats"); stats.add_argument("--db", required=True)
    args = p.parse_args()
    db = connect(args.db)
    if args.command == "init":
        print(f"Database ready: {Path(args.db).expanduser()}")
    elif args.command == "import":
        root = Path(args.source).expanduser()
        files = [root] if root.is_file() else sorted(x for x in root.rglob("*") if x.is_file() and x.suffix.lower() in {".txt", ".hh", ".log"})
        seen = inserted = duplicates = errors = hands = 0
        for f in files:
            seen += 1
            try:
                parsed = parse_file(read_text(f)); hands += len(parsed)
                for h in parsed:
                    if insert_hand(db, h, str(f)): inserted += 1
                    else: duplicates += 1
            except (OSError, UnicodeError) as e:
                errors += 1; print(f"ERROR {f}: {e}")
        db.execute("INSERT INTO import_runs(source_path,files_seen,hands_seen,inserted,duplicates,errors) VALUES(?,?,?,?,?,?)",
                   (str(root), seen, hands, inserted, duplicates, errors)); db.commit()
        print(f"Files: {seen} | hands: {hands} | inserted: {inserted} | duplicates: {duplicates} | errors: {errors}")
        print("Note: parser results are provisional until validated against real WPN PLO5 samples.")
    elif args.command == "stats":
        total = db.execute("SELECT COUNT(*) FROM hands").fetchone()[0]
        for variant, count in db.execute("SELECT variant,COUNT(*) FROM hands GROUP BY variant ORDER BY variant"):
            print(f"{variant}: {count}")
        print(f"Total imported: {total}")
        print("Win-rate and player statistics are intentionally withheld until settlement parsing is validated.")
    db.close()

if __name__ == "__main__": main()
