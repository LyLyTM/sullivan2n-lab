# sullivan2n-lab

Census exact cho **giả thuyết lân cận cấp hai của Sullivan** và **bất
đẳng thức hai quan hệ phản xạ**.

Cảm hứng từ abstract của Jionghua Chang, Yaokun Feng, Yueyue Zhao,
*A two-relation inequality and Sullivan's second neighbourhood
conjecture* (arXiv:2612.38920, nộp 23/12/2026,
https://arxiv.org/abs/2612.38920). Chỉ đọc abstract: lab **không** tái
lập chứng minh của tác giả (Hall, Rado, dạng alternating trace...).
Khẳng định của tác giả (chưa tái lập ở đây): mọi đồ thị có hướng
(oriented graph) có đỉnh `v` với `|N++(v)| >= |N-(v)|`, trong đó
`N-(v)` là tập đỉnh vào và `N++(v)` là tập đỉnh ở khoảng cách đúng
hai; tổng quát hơn, nếu `A`, `B` là hai quan hệ phản xạ trên tập hữu
hạn `V` sao cho không có cặp phân biệt `i, j` với `iAj` và `jBi`, và
`C = AB ∪ BA`, thì có `i` với `|C(i)| + 1 >= |A(i)| + |B(i)|`, kể cả
với trọng số không âm trên `V`.

Mô hình lab tự định nghĩa tường minh trong `sullivan2nlab/core.py`:
đồ thị có hướng là ba trạng thái cho mỗi cặp không thứ tự (không
cạnh, `i->j`, `j->i`); slack Sullivan của `v` là
`|N++(v)| - |N-(v)|`, `v` là chứng nhân khi slack `>= 0`. Hai quan hệ
biểu diễn bằng mặt nạ bit hàng, slack của `i` là
`|C(i)| + 1 - |A(i)| - |B(i)|`; bản có trọng số của lab (diễn giải
tường minh, abstract không ghi công thức) là
`w(C(i)) + w_i - w(A(i)) - w(B(i))`. Mọi số đếm là số nguyên, tỉ lệ là
`Fraction`, thư viện chuẩn thuần.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 24 test
python3 -m benchmarks.bench                # 10 bảng census, ~72 giây
```

## Phát hiện (census exact, phạm vi ghi rõ)

- **Sullivan đúng ở mọi census và đẳng thức hiếm dần theo n**: đồ thị
  có hướng có nhãn `n=3` (27 đồ thị), `n=4` (729), `n=5` (59.049):
  max slack không bao giờ âm; tỉ lệ đồ thị mà chứng nhân tốt nhất chỉ
  đạt đẳng thức tụt 77,78% → 42,39% → 15,10%. Nhưng slack trung bình
  theo đỉnh âm và âm dần (`-14/27`, `-47/81`, `-1180/2187 ≈ -0,54`):
  bất đẳng thức sống nhờ đỉnh tốt nhất, không nhờ trung bình. Số
  chứng nhân ở `n=5` là `{1: 6855, 2: 22170, 3: 19650, 4: 8925,
  5: 1449}` — đồ thị mọi đỉnh đều là chứng nhân chỉ 2,45%.
- **Trong tournament, đẳng thức là toàn bộ nội dung**: vì
  `N++(v) ⊆ N-(v)` nên slack luôn `<= 0`; census tournament
  `n=3..7` (tới 2.097.152 đồ thị ở `n=7`) max slack đúng 0 ở mọi đồ
  thị. Số chứng nhân không bao giờ bằng 2 (census `n<=7`), và đỉnh
  bậc vào nhỏ nhất luôn là chứng nhân — mọi đỉnh bậc vào nhỏ nhất,
  không chỉ một đỉnh trong số đó (`minin_all` = 100% mọi census
  tournament). Họ cấu trúc: tournament truyền dẫn slack
  `(0,-1,...,-(n-1))` đúng một chứng nhân; chu trình có hướng và
  tournament đều vòng (cyclic regular) mọi đỉnh slack đúng 0;
  `K_{a,b}` hướng `A->B` có đúng `a` chứng nhân slack 0, phía `B`
  slack `-a`.
- **Heuristic bậc vào nhỏ nhất gần đúng nhưng không phải định lý ở
  đồ thị có hướng thưa**: census `n=5` một đỉnh bậc vào nhỏ nhất nào
  đó luôn là chứng nhân (100%), nhưng chọn đỉnh đầu tiên theo nhãn
  chỉ đúng 98,55%, mọi đỉnh bậc vào nhỏ nhất đều là chứng nhân chỉ
  94,75%, và đỉnh bậc ra lớn nhất tệ hơn (any 94,46%, all 72,84%).
  Mẫu ngẫu nhiên seed cố định phá vỡ cả bản "any": `n=12, p=0,5` hụt
  2/2.000 mẫu, `n=40, p=0,2` hụt 1/2.000, trong khi Sullivan vẫn đúng
  2.000/2.000 ở mọi cấu hình `n ∈ {8,12,20,40}`, `p ∈ {0,2; 0,5; 0,9}`.
  Tỉ lệ chứng nhân trung bình tăng theo mật độ và cỡ: `n=40, p=0,5`
  là 0,9997.
- **Điều kiện oriented chịu lực, nhưng hai biến thể nới lỏng sống
  sót**: cho phép cạnh hai chiều (digraph), census `n=5`
  (1.048.576 đồ thị) Sullivan chỉ còn đúng 93,77% và biến thể Seymour
  (`|N++| >= |N+|`) 98,30%. Ngược lại biến thể đếm đỉnh tới được bằng
  đúng hai bước (kể cả đỉnh ra trực tiếp nếu cũng tới được bằng hai
  bước) đúng 100% ở `n=3` và `n=5` nhưng hụt 6/4.096 ở `n=4` và
  1/4 ở `n=2` — không đơn điệu theo n trong census; biến thể gộp cả
  `N+` lẫn hai bước (`within2`) đúng 100% mọi census `n<=5`.
- **Hai quan hệ: điều kiện cấm là sắc**: census cặp quan hệ phản xạ
  thỏa điều kiện cấm `n=3` (729 cặp), `n=4` (531.441 cặp): max slack
  không bao giờ âm, tỉ lệ chỉ-đẳng-thức 67,90% → 27,04%, số chứng
  nhân `n=4` là `{1: 4896, 2: 50490, 3: 207792, 4: 268263}` (mọi đỉnh
  là chứng nhân ở 50,48% — phổ biến hơn hẳn phía đồ thị). Bỏ điều
  kiện cấm: `n=2` có đúng 1/16 cặp vi phạm, `n=3` có 140/4.096
  (3,42%), max slack xuống tới `-2`. Slack trung bình theo đỉnh đổi
  dấu theo n (`-26/729` ở `n=3`, `+3299/19683 ≈ 0,17` ở `n=4`) —
  khác phía Sullivan. Trường hợp `A = B` (điều kiện cấm thành phản
  xứng ngoài đường chéo) census `n=5` max slack `{0: 32349, 1: 22380,
  2: 4320}`; `A = I` cho slack đồng nhất 0 mọi đỉnh vì `C = B`.
- **Trọng số không âm chịu lực trong diễn giải của lab**: census
  `n=3` mọi cặp quan hệ × mọi `w ∈ {0,1,2,3}^3` (46.656 trường hợp)
  0 vi phạm, max slack nhỏ nhất đúng 0, và 71,07% trường hợp max
  slack đúng 0. Trọng số âm nhỏ vẫn chưa phá được ở `n=3`
  (`w ∈ {-1,0,1}^3`: 0/19.683 vi phạm) nhưng mẫu ngẫu nhiên
  `w` nguyên trong `[-3,3]` phá được từ `n=4`: vi phạm
  40/68/81/80 trên 20.000 mẫu ở `n=4/5/6/8`, max slack xuống `-3`.

## Giới hạn

- Chỉ đọc abstract; không tái lập chứng minh, và công thức trọng số
  là diễn giải của lab chứ không trích từ bài báo.
- Census đồ thị có hướng dừng ở `n=5` (`3^15` ở `n=6` vượt tầm vòng
  lặp Python thuần trong thời gian hợp lý); tournament tới `n=7`,
  hai quan hệ tới `n=4`. Ngoài đó là mẫu ngẫu nhiên seed cố định và
  họ cấu trúc, không phải census.
- Biến thể Seymour chỉ được đếm ở census nhỏ; lab không khẳng định gì
  về giả thuyết Seymour tổng quát.

## English summary

Exact censuses for Sullivan's second neighbourhood conjecture and the
two-relation inequality (arXiv:2612.38920, abstract only; the authors'
proof is not reproduced). Oriented graphs up to `n=5`, tournaments up
to `n=7` (where max slack is always exactly 0 and the witness count
is never 2), digraph variants showing the oriented hypothesis is
load-bearing (93.77% at `n=5`) while two relaxed variants survive the
census, reflexive relation pairs up to `n=4` (531,441 pairs) with the
forbidden-pair condition shown sharp (140/4,096 violations without
it at `n=3`), and weighted censuses where nonnegative weights hold
exactly but negative weights break the lab's weighted form from
`n=4`. Standard library only; 24 tests, 10 benchmark tables.
