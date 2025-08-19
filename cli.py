import argparse
from typing import List, Optional

from .quine_mccluskey import QuineMcCluskey, Implicant


def parse_int_list(value: Optional[str]) -> List[int]:
    if not value:
        return []
    parts = [p.strip() for p in value.replace(',', ' ').split() if p.strip()]
    try:
        return [int(p) for p in parts]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid integer in list: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="qm",
        description="Quine–McCluskey Boolean minimization (SOP) with Petrick's method",
    )
    parser.add_argument(
        "minterms",
        type=str,
        help="Space/comma-separated list of minterms (e.g. '1,2,5 7')",
    )
    parser.add_argument(
        "-n",
        "--num-variables",
        type=int,
        default=None,
        help="Number of variables (optional; inferred from max term if omitted)",
    )
    parser.add_argument(
        "-d",
        "--dont-cares",
        type=str,
        default=None,
        help="Space/comma-separated list of don't-care terms",
    )
    parser.add_argument(
        "-v",
        "--vars",
        type=str,
        default=None,
        help="Comma-separated variable names (e.g. 'A,B,C'). Defaults to X1..Xn",
    )
    parser.add_argument(
        "--show-steps",
        action="store_true",
        help="Print intermediate steps (prime implicants, selections)",
    )

    args = parser.parse_args()

    minterms = parse_int_list(args.minterms)
    dont_cares = parse_int_list(args.dont_cares) if args.dont_cares is not None else []

    if args.vars:
        variable_names = [v.strip() for v in args.vars.split(',') if v.strip()]
    else:
        variable_names = None

    qm = QuineMcCluskey(show_steps=args.show_steps)
    essential, additional = qm.minimize(minterms, args.num_variables, dont_cares)

    # num_variables determination for formatting
    if args.num_variables is not None:
        num_vars = args.num_variables
    else:
        all_terms = minterms + dont_cares
        max_term = max(all_terms) if all_terms else 0
        num_vars = max(1, max_term.bit_length())

    expression = qm.format_sop([*essential, *additional], num_vars, variable_names)

    print("Essential prime implicants (PI thiết yếu):")
    for imp in essential:
        print(f"  {imp}")
    if additional:
        print("Additional implicants (qua Petrick) / PI bổ sung:")
        for imp in additional:
            print(f"  {imp}")
    print("Minimal SOP / Biểu thức tổng tối thiểu:")
    print(expression)


if __name__ == "__main__":
    main()

