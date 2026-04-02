// CSC410 Assignment 3: Problem 3

predicate sorted(a: array<int>, l: int, u: int)
  reads a
  {
    forall i, j :: 0 <= l <= i <= j <= u < a.Length ==> a[i] <= a[j]
  }

predicate exists_pair_prod(a: array<int>, prod: int)
   reads a
{
   exists i,j | 0 <= i < j < a.Length :: a[i] * a[j] == prod
}

predicate bounded_values(a : array<int>)
  reads a 
{
  forall i :: 0 <= i < a.Length ==> 0 <= a[i] <= 50
}

method TwoPointerProduct(a: array<int>, prod: int) returns (p1: int, p2: int) 
   requires sorted(a, 0, a.Length - 1)
   requires bounded_values(a)
   ensures (p1 == p2 == -1 && !exists_pair_prod(a,prod)) 
           || (0 <= p1 < a.Length && 0 <= p2 < a.Length && a[p1] * a[p2] == prod) // <-- prove this for problem 3
{
   if a.Length <= 1 { 
      p1 := -1;
      p2 := -1;
      return; 
   }
   var l, r := 0, a.Length-1;
 
    while l < r
        invariant 0 <= l <= r < a.Length
        invariant sorted(a, 0, a.Length - 1)
        invariant bounded_values(a)

        //(左侧排除): 所有 0 <= i < l 的元素已排除
        invariant forall i, j :: 0 <= i < l && 0 <= j < a.Length ==> a[i] * a[j] != prod

        // (右侧排除): 所有 r < j < a.Length 的元素已排除
        invariant forall i, j :: 0 <= i < a.Length && r < j < a.Length ==> a[i] * a[j] != prod
        decreases r - l
    {
        if (a[l] * a[r] == prod) {
            p1 := l;
            p2 := r;
            return;
        } else if (a[l] * a[r] < prod) {
            // 证明新的 l (旧的 l) 及其与所有元素的乘积 != prod
            
            // 由于 a[l] * a[r] < prod 且数组有序且元素非负 (bounded_values)
            // 则对于所有 k >= r 的 j，a[l] * a[j] 也会 >= a[l] * a[r] > prod
            // 而对于所有 k < r 的 j， a[l] * a[j] < a[l] * a[r] < prod
            // 综上 a[l] 与任何元素的乘积都不可能等于 prod
            
            // 显式断言 简化验证器工作：
            assert forall j :: 0 <= j < a.Length ==> a[l] * a[j] != prod;

            l := l + 1; 
        } else {
            // 证明新的 r (旧的 r) 及其与所有元素的乘积 != prod
            
            // 由于 a[l] * a[r] > prod 且数组有序且元素非负 (bounded_values)
            // 则对于所有 k <= l 的 i，a[i] * a[r] 也会 <= a[l] * a[r] > prod
            // 而对于所有 k > l 的 i，a[i] * a[r] > prod
            // 综上 a[r] 与任何元素的乘积都不可能等于 prod
            
            // 显式断言 简化验证器工作：
            assert forall i :: 0 <= i < a.Length ==> a[i] * a[r] != prod;
            r := r - 1;
        }
    }
    // 循环退出后的证明（确保最终后置条件成立）
    // 循环退出时 l >= r
    // 左右侧排除 确保所有 [0, l) 区间和 (r, a.Length) 区间的配对都已排除
    // 综上 整个数组 a[0..a.Length-1] 都被排除在乘积等于 prod 的可能性之外
    assert !exists_pair_prod(a, prod);

    p1 := -1;
    p2 := -1;
}