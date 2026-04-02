// CSC410 Assignment 3: Problem 5

// 辅助函数: 将自然数 n 映射到自然数对 (i, k)
function unpair(n: nat): (nat, nat)
  decreases n
{
    // Add an implementation of this function for Problem 5
    if n == 0 then (0, 0)
    else
        var (x, y) := unpair(n - 1);
        if x == 0 then (y + 1, 0)
        else (x - 1, y + 1)
}

// 辅助函数: 计算第d条对角线的起始位置
function diagonalStart(d: nat): nat
{
  if d == 0 then 0
  else diagonalStart(d - 1) + d
} 

// 辅助引理: 证明unpair是满射
lemma unpairSurjective(i: nat, k: nat)
  ensures exists n: nat :: unpair(n) == (i, k)
{
  // 构造n值：在第(i+k)条对角线上，位置为k
  var d := i + k;  // 对角线编号
  var n := diagonalStart(d) + k;
  unpairAtDiagonal(d, k, i);
  assert unpair(n) == (i, k);
}

// 辅助引理: 在第d条对角线上 位置为k的元素对应的(i, k)对
lemma unpairAtDiagonal(d: nat, k: nat, i: nat)
  requires d == i + k
  ensures unpair(diagonalStart(d) + k) == (i, k)
{
  if d == 0 {
    assert k == 0 && i == 0;
    assert unpair(0) == (0, 0);
  } else {
    if k == 0 {
      // 位置k为0时，递归调用上一条对角线的最后一个元素
      unpairAtDiagonal(d - 1, d - 1, 0);
      assert unpair(diagonalStart(d - 1) + (d - 1)) == (0, d - 1);
      assert unpair(diagonalStart(d)) == (d, 0);
    } else {
      // 位置k不为0时，递归调用同一条对角线的前一个位置
      unpairAtDiagonal(d, k - 1, i + 1);
      assert unpair(diagonalStart(d) + (k - 1)) == (i + 1, k - 1);
      assert unpair(diagonalStart(d) + k) == (i, k);
    }
  }
}           

// 辅助函数: 计算leprechaun藏身位置
function whack(i: nat): nat
{
  var (x, y) := unpair(i);
  x + i * y
}

method WhackTheLeprechaun(i: nat, k: nat)
{
  // 调用引理 保证目标时间存在调用引理
  unpairSurjective(i, k);

  // 计算目标时间t_prime_min 使得 i + t_prime_min * k == whack(t_prime_min)
  ghost var t_prime_min: nat :| unpair(t_prime_min) == (i, k);
  assert t_prime_min >= 0;

  var t := 0;
  // For Problem 5, prove that this loop terminates and therefore we eventually whack the leprechaun!
  // You may also add additional functions/lemmas if needed
  while i + t * k != whack(t)
    invariant t <= t_prime_min
    decreases t_prime_min - t
    {t := t + 1; }
}