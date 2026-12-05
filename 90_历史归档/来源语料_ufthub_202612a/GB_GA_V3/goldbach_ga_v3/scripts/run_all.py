"""Run built-in tests and finite verification; output machine-readable evidence.

No third-party dependencies. It does NOT prove the universal conjecture.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from goldbach_lab.goldbach import goldbach_pairs, centered_exact_pairs, verify_even_range, crt_exact_survivor_count
from goldbach_lab.primes import primes_upto, segmented_primes


def main():
    resdir = ROOT / 'results'
    resdir.mkdir(exist_ok=True)
    test = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                          cwd=ROOT, env={**__import__('os').environ,
                                         'PYTHONPATH': str(ROOT / 'src')},
                          capture_output=True, text=True)
    (resdir / 'tests.log').write_text(test.stdout + '\n' + test.stderr, encoding='utf-8')
    if test.returncode != 0:
        print(test.stderr, file=sys.stderr)
        raise SystemExit('unit tests failed')
    started = time.perf_counter()
    verification = verify_even_range(200000)
    elapsed = time.perf_counter() - started
    verification['wall_seconds_machine_specific'] = round(elapsed, 5)
    verification['environment'] = {'python': sys.version.split()[0], 'platform': sys.platform}
    (resdir / 'finite_verification.json').write_text(
        json.dumps(verification, indent=2, ensure_ascii=False), encoding='utf-8')
    counts = []
    for n in [4,6,8,10,30,100,300,1000,10000,100000,200000]:
        pairs = goldbach_pairs(n)
        c_pairs = centered_exact_pairs(n)
        assert pairs == c_pairs, (n, pairs, c_pairs)
        counts.append({'n': n, 'unordered_representations': len(pairs),
                       'ordered_representations': 2 * len(pairs) - int(any(p == q for p, q in pairs)),
                       'first_pair': pairs[0], 'last_pair': pairs[-1]})
    (resdir / 'sample_counts.json').write_text(json.dumps(counts, indent=2), encoding='utf-8')
    density = [crt_exact_survivor_count(n, z) for n,z in [(30, 3), (100, 5), (1000, 5), (1000, 7), (1000, 11)]]
    (resdir / 'local_density.json').write_text(json.dumps(density, indent=2), encoding='utf-8')
    prime_crosscheck = {
        'limit': 100000, 'matching': list(segmented_primes(100000)) == primes_upto(100000),
        'prime_count': len(primes_upto(100000)),
    }
    assert prime_crosscheck['matching']
    (resdir / 'prime_generator_crosscheck.json').write_text(
        json.dumps(prime_crosscheck, indent=2), encoding='utf-8')
    print(json.dumps({'unit_test_result': 'PASS', 'verification': verification,
                      'sample_counts': counts, 'prime_crosscheck': prime_crosscheck},
                     indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
