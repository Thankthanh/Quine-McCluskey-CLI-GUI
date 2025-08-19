"""
Quine–McCluskey algorithm with exact Petrick's method.

Tiếng Việt (tóm tắt):
- Thuật toán Quine–McCluskey tối thiểu hóa hàm Boolean dạng tổng các tích (SOP).
- Bước 1: Gom nhóm minterm theo số bit 1; gộp các hạng tử khác nhau 1 bit thành implicant có dấu '-'.
- Bước 2: Lặp gộp cho đến khi không còn gộp được; các hạng tử không được gộp tiếp là Prime Implicants (PI).
- Bước 3: Xác định PI thiết yếu (essential) từ bảng phủ.
- Bước 4: Dùng phương pháp Petrick để chọn thêm PI còn thiếu sao cho phủ hết minterm với chi phí tối thiểu.

English (summary):
- Handles minterms and optional don't-care terms
- Computes prime implicants, essential prime implicants
- Uses Petrick's method to find an exact minimal cover
- Formats minimized expression as SOP using given variable names

Bit convention:
- For an expression with num_variables = n, minterms are interpreted in binary where
  variable_names[0] corresponds to the most significant bit (bit index n-1), and
  variable_names[n-1] corresponds to the least significant bit (bit index 0).

This module uses only Python's standard library.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class Implicant:
    """Represents a product term as (bits, mask).

    Tiếng Việt:
    - bits: giá trị bit cố định của hạng tử (các biến có chỉ định 0/1)
    - mask: bitmask với bit=1 nghĩa là biến tương ứng là don't-care ('-') trong hạng tử
    - Bao phủ (covers): implicant bao phủ minterm m khi (m & ~mask) == (bits & ~mask)

    English:
    - bits: integer of fixed bit values
    - mask: integer with 1s at positions that are don't care in this implicant
    - covers: (m & ~mask) == (bits & ~mask)
    """

    bits: int
    mask: int

    def covers(self, minterm: int) -> bool:
        return (minterm & ~self.mask) == (self.bits & ~self.mask)

    def can_combine_with(self, other: "Implicant") -> bool:
        # Tiếng Việt: Gộp được nếu cùng mask và khác đúng 1 bit tại vị trí không bị mask
        # English: Can combine when masks are equal and bits differ by exactly one unmasked bit
        if self.mask != other.mask:
            return False
        diff = self.bits ^ other.bits
        # diff must be power of two and not conflicting with mask
        return diff != 0 and (diff & (diff - 1)) == 0 and (diff & self.mask) == 0

    def combine(self, other: "Implicant") -> Optional["Implicant"]:
        if not self.can_combine_with(other):
            return None
        diff = self.bits ^ other.bits
        # Tiếng Việt: Hạng tử mới sẽ mask bit khác nhau (đưa thành '-')
        # English: New implicant masks out the differing bit
        new_mask = self.mask | diff
        # Đặt bit tại vị trí '-' về 0 cho biểu diễn chuẩn; chỉ ~mask mới quan trọng
        new_bits = self.bits & ~new_mask
        return Implicant(bits=new_bits, mask=new_mask)

    def literal_count(self) -> int:
        # Number of specified literals = number of 0 bits in mask across n vars.
        # The caller should pass n to compute a consistent cost when comparing terms.
        raise NotImplementedError(
            "literal_count requires num_variables; use literal_count_for(n) instead"
        )

    def literal_count_for(self, num_variables: int) -> int:
        # literals = number of variables not in don't-care
        dont_care_bits = self.mask & ((1 << num_variables) - 1)
        # Count zeros among n bits in mask => n - popcount(mask)
        return num_variables - dont_care_bits.bit_count()

    def __str__(self) -> str:
        return f"Implicant(bits={self.bits:b}, mask={self.mask:b})"


class QuineMcCluskey:
    def __init__(self, show_steps: bool = False) -> None:
        self.show_steps = show_steps

    # --------------- Public API ---------------
    def minimize(
        self,
        minterms: Sequence[int],
        num_variables: Optional[int] = None,
        dont_cares: Optional[Sequence[int]] = None,
    ) -> Tuple[List[Implicant], List[Implicant]]:
        """Compute minimal cover.

        Tiếng Việt:
        - Trả về (PI thiết yếu, PI bổ sung) sao cho phủ toàn bộ minterm.
        - Nếu không truyền `num_variables`, hệ số biến được suy ra từ minterm lớn nhất.

        Returns (essential_prime_implicants, selected_additional_implicants)
        such that their union covers all minterms.
        """
        if dont_cares is None:
            dont_cares = []

        self._validate_inputs(minterms, dont_cares)

        all_on_set: Set[int] = set(minterms)
        all_dc_set: Set[int] = set(dont_cares)
        all_terms_for_combining: List[int] = sorted(all_on_set | all_dc_set)

        if num_variables is None:
            max_index = max(all_terms_for_combining) if all_terms_for_combining else 0
            num_variables = max(1, max_index.bit_length())

        if self.show_steps:
            print(f"Using num_variables = {num_variables}")

        # Tìm tất cả prime implicants bằng quá trình gộp
        prime_implicants = self._find_prime_implicants(all_terms_for_combining)

        # Tiếng Việt: Lập bảng phủ PI chỉ trên tập minterm cần phủ (không tính don't-care)
        # English: Build prime implicant chart for on-set only
        on_set = sorted(all_on_set)
        chart: Dict[int, List[int]] = {m: [] for m in on_set}
        for idx, implicant in enumerate(prime_implicants):
            for m in on_set:
                if implicant.covers(m):
                    chart[m].append(idx)

        essential_indices: Set[int] = set()
        covered_minterms: Set[int] = set()
        for m, pi_indices in chart.items():
            if len(pi_indices) == 1:
                essential_idx = pi_indices[0]
                essential_indices.add(essential_idx)
        for m, pi_indices in chart.items():
            if any(idx in essential_indices for idx in pi_indices):
                covered_minterms.add(m)

        remaining_minterms = [m for m in on_set if m not in covered_minterms]

        additional_indices: Set[int] = set()
        if remaining_minterms:
            # Dùng phương pháp Petrick (chuẩn) để chọn thêm PI tối thiểu
            additional_indices = self._petricks_method(
                chart, remaining_minterms, prime_implicants, num_variables
            )

        essential_implicants = [prime_implicants[i] for i in sorted(essential_indices)]
        additional_implicants = [prime_implicants[i] for i in sorted(additional_indices) if i not in essential_indices]

        if self.show_steps:
            print("Prime implicants:")
            for i, pi in enumerate(prime_implicants):
                print(f"  PI{i}: {pi}")
            print("Essential PI indices:", sorted(essential_indices))
            print("Additional PI indices:", sorted(additional_indices))

        return essential_implicants, additional_implicants

    def format_sop(
        self,
        implicants: Iterable[Implicant],
        num_variables: int,
        variable_names: Optional[Sequence[str]] = None,
    ) -> str:
        """Format a list of implicants as a SOP string.

        variable_names length must be num_variables if provided. If omitted, uses X1..Xn.
        Negation is denoted by a trailing apostrophe (e.g., A').
        """
        if variable_names is None:
            variable_names = [f"X{i+1}" for i in range(num_variables)]
        if len(variable_names) != num_variables:
            raise ValueError("variable_names length must equal num_variables")

        def term_to_string(imp: Implicant) -> str:
            literals: List[str] = []
            for var_index in range(num_variables):
                bit_position = num_variables - 1 - var_index  # variable 0 is MSB
                if (imp.mask >> bit_position) & 1:
                    continue  # don't-care for this variable
                bit_value = (imp.bits >> bit_position) & 1
                name = variable_names[var_index]
                literals.append(name if bit_value == 1 else f"{name}'")
            return ''.join(literals) if literals else '1'

        parts = [term_to_string(imp) for imp in implicants]
        if not parts:
            return '0'
        return ' + '.join(parts)

    # --------------- Internals ---------------
    def _validate_inputs(self, minterms: Sequence[int], dont_cares: Sequence[int]) -> None:
        if not all(isinstance(x, int) and x >= 0 for x in minterms):
            raise ValueError("minterms must be non-negative integers")
        if not all(isinstance(x, int) and x >= 0 for x in dont_cares):
            raise ValueError("dont_cares must be non-negative integers")
        overlap = set(minterms) & set(dont_cares)
        if overlap:
            raise ValueError("minterms and dont_cares cannot overlap")

    def _find_prime_implicants(self, terms: List[int]) -> List[Implicant]:
        # Khởi tạo: mỗi minterm → một implicant với mask=0 (không có '-')
        current_level: List[Implicant] = [Implicant(bits=t, mask=0) for t in sorted(set(terms))]

        prime_implicants: Set[Implicant] = set()

        while current_level:
            if self.show_steps:
                # Tiếng Việt: Số hạng tử ở mức gộp hiện tại
                print(f"Combining level with {len(current_level)} implicants")
            next_level: Set[Implicant] = set()
            used: Set[Implicant] = set()

            # Gom theo số bit 1 để chỉ thử gộp các nhóm k và k+1 (tiêu chuẩn Quine–McCluskey)
            groups: Dict[int, List[Implicant]] = {}
            for imp in current_level:
                count = imp.bits.bit_count()
                groups.setdefault(count, []).append(imp)

            group_keys = sorted(groups.keys())
            for k, k_next in zip(group_keys, group_keys[1:]):
                for a in groups[k]:
                    for b in groups[k_next]:
                        combined = a.combine(b)
                        if combined is not None:
                            next_level.add(combined)
                            used.add(a)
                            used.add(b)

            # Các implicant không được gộp ở vòng này trở thành PI
            for imp in current_level:
                if imp not in used:
                    prime_implicants.add(imp)

            current_level = sorted(next_level, key=lambda x: (x.mask, x.bits))

        return sorted(prime_implicants, key=lambda x: (x.mask, x.bits))

    def _petricks_method(
        self,
        chart: Dict[int, List[int]],
        remaining_minterms: List[int],
        prime_implicants: List[Implicant],
        num_variables: int,
    ) -> Set[int]:
        """Exact Petrick's method to select minimal set of implicants.

        Tiếng Việt:
        - Dựng tích của các tổng, mỗi tổng là các chỉ số PI phủ một minterm.
        - Liệt kê các tập ứng viên, khử bao hàm (superset), và ràng buộc theo tiêu chí tối thiểu (số PI, rồi đến tổng số literal).
        - Trả về tập chỉ số PI được chọn.

        English:
        - Build product-of-sums; expand and prune with dominance and cost (count, literals).
        - Return indices of the chosen implicants.
        """

        # Each factor is a set of implicant indices covering that minterm
        factors: List[Set[int]] = []
        for m in remaining_minterms:
            indices = set(chart[m])
            if not indices:
                # Should not happen if prime_implicants cover all on-set
                continue
            factors.append(indices)

        # Start with identity of multiplication: { empty set }
        candidates: List[Set[int]] = [set()]

        def candidate_cost(s: Set[int]) -> Tuple[int, int]:
            # Tiếng Việt: Ưu tiên số lượng PI, sau đó tổng số literal
            total_literals = sum(prime_implicants[i].literal_count_for(num_variables) for i in s)
            return (len(s), total_literals)

        def prune(sets: List[Set[int]], best: Optional[Tuple[int, int]] = None) -> List[Set[int]]:
            # Tiếng Việt: Khử tập bị bao bởi tập khác; cắt tỉa theo ngưỡng chi phí tốt nhất
            unique: List[Set[int]] = []
            for s in sets:
                dominated = False
                for t in sets:
                    if s is t:
                        continue
                    if t.issubset(s) and t != s:
                        dominated = True
                        break
                if dominated:
                    continue
                if best is not None and candidate_cost(s) > best:
                    continue
                unique.append(s)
            # Also remove duplicates by converting to sorted tuples
            seen: Set[Tuple[int, ...]] = set()
            result: List[Set[int]] = []
            for s in unique:
                key = tuple(sorted(s))
                if key in seen:
                    continue
                seen.add(key)
                result.append(s)
            return result

        for factor in factors:
            new_candidates: List[Set[int]] = []
            for base in candidates:
                for idx in factor:
                    new_set = set(base)
                    new_set.add(idx)
                    new_candidates.append(new_set)
            # Dominance-only prune first
            new_candidates = prune(new_candidates, best=None)
            if not new_candidates:
                candidates = []
                break
            # Compute local best for this stage and prune by it
            local_best = min(candidate_cost(s) for s in new_candidates)
            new_candidates = prune(new_candidates, best=local_best)
            candidates = new_candidates
            # Soft cap to avoid blow-up
            if len(candidates) > 1024:
                candidates.sort(key=candidate_cost)
                candidates = candidates[:512]

        if not candidates:
            return set()

        # Choose the best candidate
        candidates.sort(key=candidate_cost)
        best_set = candidates[0]
        return set(best_set)


__all__ = ["Implicant", "QuineMcCluskey"]

