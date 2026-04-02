// CSC410 Assignment 3: Problem 1

// Problem 1:
// An in-place array reversal algorithm that reverses the elements of an array
// Given the postcondition asserting the correctness of the reversal
// The entry method reverse( ) has already been annotated with the necessary postconditions
// Add the necessary annotations to prove this postcondition.

predicate is_reversed(s : seq<int>, t : seq<int>)
{
    |s| == |t| && forall i: int :: 0 <= i < |s|  ==> s[i] == t[|t| - i - 1]
}

method reverse(a: array<int>) 
   modifies a
   ensures is_reversed(a[..], old(a[..])) // <-- Prove this for Problem 1
{
    if a.Length <= 1 {
        return;
    }

    var l, r := 0, a.Length - 1;

    // 使用 ghost 变量捕获原始数组的序列值 作为不变式的参考
    ghost var old_a_seq := a[..]; 
 
    while l < r
        // 1. 边界和终止条件不变式
        invariant 0 <= l && r < a.Length
        invariant l <= r + 1
        
        // 2. 索引对称不变式
        invariant r == a.Length - 1 - l
        
        // 3. 正确性不变式 (I1): 已逆转部分的正确性

        // 左侧已处理部分 (0..l-1) 已经正确逆转
        invariant forall k :: 0 <= k < l ==> a[k] == old_a_seq[a.Length - 1 - k]
        // 右侧已处理部分 (r+1..a.Length-1) 已经正确逆转
        invariant forall k :: r < k < a.Length ==> a[k] == old_a_seq[a.Length - 1 - k]
        
        // 4. 正确性不变式 (I2): 未处理部分保持原始值
        invariant forall k :: l <= k <= r ==> a[k] == old_a_seq[k]
        
        // 5. 终止性终止量
        decreases r - l
    {
        // 交换 a[l] 和 a[r]
        a[l], a[r] := a[r], a[l]; 
        
        // 维护 I1 左侧扩展 (l 处的新值)
        // 证明 a[l] == old_a_seq[a.Length - 1 - l]
        calc {
            a[l];
            // 步骤 1: a[l] 的新值等于交换前 a[r] 的值
            == { assert a[l] == old_a_seq[r]; } 
            old_a_seq[r];
            
            // 步骤 2: 使用索引对称不变式的等价形式 (r == a.Length - 1 - l) 代换
            == { assert r == a.Length - 1 - l; } 
            old_a_seq[a.Length - 1 - l];
        }

        // 维护 I1 右侧扩展 (r 处的新值)
        // 证明 a[r] == old_a_seq[a.Length - 1 - r]
        calc {
            a[r];
            // 步骤 1: a[r] 的新值等于交换前 a[l] 的值
            == { assert a[r] == old_a_seq[l]; } 
            old_a_seq[l];
            
            // 步骤 2: 使用索引对称不变式的等价形式 (l == a.Length - 1 - r) 代换
            == { assert l == a.Length - 1 - r; }
            old_a_seq[a.Length - 1 - r];
        }

        // 维护 I2 缩小：断言 l+1..r-1 (新的未处理部分) 保持不变
        assert forall k :: l + 1 <= k <= r - 1 ==> a[k] == old_a_seq[k];
        
        r := r - 1;
        l := l + 1;
    }
}