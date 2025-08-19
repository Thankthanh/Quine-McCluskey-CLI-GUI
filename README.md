## Quine–McCluskey CLI

Minimal Python implementation of the Quine–McCluskey algorithm with exact Petrick's method, exposed as a simple CLI.

### Usage

Run from the project root:

```bash
python -m mc.cli "1,2,5,7" -n 3 -v A,B,C
```

Options:
- `minterms` (positional): list of minterms (space/comma separated)
- `-n/--num-variables`: number of variables (optional)
- `-d/--dont-cares`: list of don't-care terms
- `-v/--vars`: comma-separated variable names (default X1..Xn)
- `--show-steps`: print intermediate steps

### Examples

```bash
# Example 1: 3 variables, minterms 0,1,2,5,6,7
python -m mc.cli "0,1,2,5,6,7" -n 3 -v A,B,C

# Example 2: infer number of vars automatically
python -m mc.cli "1 3 7 11" -v W,X,Y,Z

# Example 3: with don't cares
python -m mc.cli "1,3,7" -d "0,2" -n 3 -v A,B,C
```

### Notes
- Variable ordering: first name corresponds to MSB. For `-n 3 -v A,B,C`, minterm 5 (101) means A=1, B=0, C=1.
- Output format uses apostrophe for negation, e.g., `A'B + AC`.

## GUI (Tkinter)

Run the GUI:

```bash
python -m mc.gui
```

Fields:
- Minterms: space/comma-separated integers
- Don't cares: optional list
- Number of variables: optional (auto-inferred if empty)
- Variable names: optional comma list (first is MSB)
- Show steps: prints prime implicants and Petrick progress

## Giải thích (Tiếng Việt)

### Tóm tắt thuật toán
- Bước 1: Mỗi minterm được viết dạng nhị phân trên `n` biến. Gom nhóm theo số lượng bit 1.
- Bước 2: Gộp các hạng tử của nhóm k và k+1 nếu khác nhau đúng 1 bit → tạo hạng tử có dấu `-` ở vị trí đó. Lặp cho đến khi không gộp được nữa. Các hạng tử không gộp được là Prime Implicants (PI).
- Bước 3: Lập bảng phủ PI cho các minterm cần phủ; cột nào chỉ có 1 dấu `X` thì PI tương ứng là thiết yếu (essential PI).
- Bước 4: Với các minterm còn lại, dùng phương pháp Petrick (phiên bản chuẩn) để chọn thêm các PI sao cho: (1) số PI ít nhất, (2) nếu hòa thì tổng số literal ít nhất.

### Quy ước bit và tên biến
- Tên biến truyền vào theo thứ tự từ bit cao (MSB) đến thấp (LSB). Với `-n 3 -v A,B,C` thì minterm 5 (101) ứng với A=1, B=0, C=1.
- Dấu `-` trong mẫu bit (pattern) nghĩa là biến đó là don't-care (không xuất hiện trong tích).

### Lỗi thường gặp
- Kết quả bằng `0`: thường do danh sách minterm rỗng hoặc tất cả bị loại bởi don't-care.
- Nhập danh sách minterm/don’t-care có ký tự không phải số: hãy nhập bằng số nguyên, cách nhau bởi dấu cách hoặc dấu phẩy.


