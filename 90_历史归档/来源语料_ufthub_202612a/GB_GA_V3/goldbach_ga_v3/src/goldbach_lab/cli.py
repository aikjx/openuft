"""Python -m goldbach_lab / installed goldbach-lab CLI."""
import argparse
import json
from pathlib import Path

from .goldbach import (goldbach_pairs, goldbach_witness, centered_exact_pairs,
                       centered_survivors, crt_exact_survivor_count, verify_even_range)
from .primes import (incremental_primes, segmented_primes, primes_upto, is_prime64,
                     is_prime_trial, next_prime)


def main(argv=None):
    parser = argparse.ArgumentParser(description="GA V3: exact finite prime and Goldbach lab")
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("primes", help="generate primes with exact algorithms")
    gen.add_argument("--method", choices=("incremental", "segmented", "sieve"), default="segmented")
    gen.add_argument("--count", type=int, default=25)
    gen.add_argument("--limit", type=int, default=1000)
    gen.add_argument("--segment-size", type=int, default=32768)
    gen.add_argument("--sample", type=int, default=30)
    prime = sub.add_parser("check-prime", help="64-bit deterministic MR or unbounded trial division")
    prime.add_argument("--number", required=True, type=int)
    prime.add_argument("--method", choices=("mr64", "trial"), default="mr64")
    nxt = sub.add_parser("next-prime", help="next prime strictly above n")
    nxt.add_argument("--after", required=True, type=int)
    nxt.add_argument("--method", choices=("mr64", "trial"), default="mr64")
    gb = sub.add_parser("goldbach", help="all exact unordered Goldbach pairs")
    gb.add_argument("--even", required=True, type=int)
    gb.add_argument("--method", choices=("sieve", "centered", "witness"), default="sieve")
    verify = sub.add_parser("verify", help="check each even number in a finite interval")
    verify.add_argument("--max-even", type=int, default=200000)
    verify.add_argument("--json", type=str, help="write JSON result to this file")
    den = sub.add_parser("density", help="CRT local-density and exact count")
    den.add_argument("--even", required=True, type=int)
    den.add_argument("--z", required=True, type=int)
    den.add_argument("--max-modulus", type=int, default=2000000)
    den.add_argument("--show-survivors", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "primes":
        if args.method == "incremental":
            primes = list(incremental_primes(args.count))
        elif args.method == "segmented":
            primes = list(segmented_primes(args.limit, args.segment_size))
        else:
            primes = primes_upto(args.limit)
        out = {"method": args.method, "prime_count": len(primes),
               "first": primes[:args.sample], "last": primes[-args.sample:]}
    elif args.command == "check-prime":
        out = {"n": args.number, "prime": (is_prime64(args.number)
               if args.method == "mr64" else is_prime_trial(args.number)), "method": args.method}
    elif args.command == "next-prime":
        out = {"after": args.after, "next_prime": next_prime(args.after, args.method),
               "method": args.method}
    elif args.command == "goldbach":
        if args.method == "witness":
            w = goldbach_witness(args.even)
            out = {"n": args.even, "first_witness": w}
        else:
            pairs = goldbach_pairs(args.even) if args.method == "sieve" else centered_exact_pairs(args.even)
            out = {"n": args.even, "unordered_count": len(pairs), "pairs": pairs,
                   "ordered_count": 2 * len(pairs) - (1 if any(p == q for p, q in pairs) else 0),
                   "method": args.method}
    elif args.command == "verify":
        out = verify_even_range(args.max_even)
        if args.json:
            path = Path(args.json)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
            out["result_file"] = str(path)
    elif args.command == "density":
        out = crt_exact_survivor_count(args.even, args.z, args.max_modulus)
        if args.show_survivors:
            out["surviving_offsets_d"] = centered_survivors(args.even, args.z)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
