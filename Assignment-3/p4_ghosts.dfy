// CSC410 Assignment 3: Problem 4

method MostGhosts(rooms : array<nat>) returns (index : nat)
    requires rooms.Length > 0
    ensures 0 <= index < rooms.Length
    ensures forall k :: 0 <= k < rooms.Length ==> rooms[index] >= rooms[k] // <-- prove this for Problem 4
{
    var i := 1;
    var curr := rooms[0]; 
    index := 0;

    while (i < rooms.Length)
        invariant 1 <= i <= rooms.Length
        invariant 0 <= index < i
        invariant curr == rooms[index]
        invariant forall k :: 0 <= k < i ==> rooms[index] >= rooms[k]
        decreases rooms.Length - i
    {
        if (rooms[i] >= curr) {
            curr := rooms[i];
            index := i;
        }
        i := i + 1;
    }
}


// 辅助函数：递归计算序列子范围的总和
function GhostSumRec(s: seq<nat>, start: nat, end: nat): nat
    requires start <= end
    requires end <= |s|
    decreases end - start 
{
    if start == end then 
        0
    else 
        s[start] + GhostSumRec(s, start + 1, end)
}

// 辅助函数：计算序列中所有元素的总和 (幽灵总数)
function GhostSum(s: seq<nat>): nat
{ 
    // 调用递归辅助函数，范围是 [0, |s|)
    GhostSumRec(s, 0, |s|)
}


// 辅助引理：证明如果两个数组在子范围内的值相等 则 GhostSumRec 的结果也相同
lemma Lemma_SameSum(a: seq<nat>, b: seq<nat>, start: nat, end: nat)
    decreases end - start
    requires start <= end
    requires end <= |a|
    requires |a| == |b|
    requires forall k :: start <= k < end ==> a[k] == b[k]
    ensures GhostSumRec(a, start, end) == GhostSumRec(b, start, end)
{
    // 归纳变量 L = end - start
    
    if start == end {
        // 基础情况 (Base Case): L = 0 子范围为空
        calc {
            GhostSumRec(a, start, end);
          == 0;
          == GhostSumRec(b, start, end);
        }
    } else {
        // 归纳步骤 (Inductive Step): L > 0
        
        // 证明归纳假设 (IH) 适用于子问题 [start + 1, end) 子问题长度 L-1
        // 需要证明 a 和 b 在 [start + 1, end) 上的值相等
        
        // 证明前提成立：
        // (a) 0 <= start + 1 <= end 成立
        // (b) forall k :: start + 1 <= k < end ==> a[k] == b[k] 成立
        
        // 递归调用引理 (应用 IH)
        Lemma_SameSum(a, b, start + 1, end); 
        
        calc {
            GhostSumRec(a, start, end);
          == a[start] + GhostSumRec(a, start + 1, end);
          // 应用原始 requires: a[start] == b[start] (因为 start < end)
          == b[start] + GhostSumRec(a, start + 1, end); 
          // 应用归纳假设 (IH) 的 ensures: GhostSumRec(a, start + 1, end) == GhostSumRec(b, start + 1, end)
          == b[start] + GhostSumRec(b, start + 1, end); 
          == GhostSumRec(b, start, end);
        }
    }
}


// 辅助归纳引理：证明序列的单点修改导致总和精确减 1。
lemma GhostSumDecrease_Array(old_s: seq<nat>, new_s: seq<nat>, j: nat, start: nat, end: nat)
    decreases end - start
    requires start <= end
    requires end <= |old_s|
    requires |old_s| == |new_s|
    requires start <= j < end
    requires old_s[j] > 0
    requires new_s[j] == old_s[j] - 1
    requires forall k :: 0 <= k < |old_s| && k != j ==> new_s[k] == old_s[k]
    ensures GhostSumRec(new_s, start, end) == GhostSumRec(old_s, start, end) - 1
{
    // L = end - start
    if end - start == 1 {
        // 基础情况 (Base Case): L = 1 （start == j 且 end == start + 1）
        calc {
            GhostSumRec(new_s, start, end);
          == new_s[start] + GhostSumRec(new_s, start + 1, end);
          == new_s[start] + 0;
          // 应用  new_s[start] == old_s[start] - 1 (因为 start == j)
          == (old_s[start] - 1) + 0; 
          == old_s[start] - 1;
          // 应用 old_s[start] == GhostSumRec(old_s, start, end) (因为 start == j 且 L=1)
          == GhostSumRec(old_s, start, end) - 1; 
        }
    } else {
        // 归纳步骤 (Inductive Step): L > 1
        if start == j {
            // 归纳子情况: 修改点 j = start
            
            // 调用辅助引理 Lemma_SameSum 连接 new_s 和 old_s 的尾部总和
            // 尾部 [start + 1, end) 上的所有元素都没有改变 (k != j)
            Lemma_SameSum(new_s, old_s, start + 1, end);
            
            calc {
                GhostSumRec(new_s, start, end);
              == new_s[start] + GhostSumRec(new_s, start + 1, end);
              // 应用 requires: new_s[start] == old_s[start] - 1 (因为 start == j)
              == (old_s[start] - 1) + GhostSumRec(new_s, start + 1, end);
              // 应用 Lemma_SameSum 的 ensures: 尾部总和相等
              == (old_s[start] - 1) + GhostSumRec(old_s, start + 1, end); 
              // 重新组合 GhostSumRec(old_s, start, end)
              == old_s[start] + GhostSumRec(old_s, start + 1, end) - 1;
              == GhostSumRec(old_s, start, end) - 1;
            }
        } else {
            // 归纳子情况: j > start 修改点在尾部 [start + 1, end)
            
            // 递归调用辅助引理来证明剩余子范围 [start+1, end) 上的总和减 1
            GhostSumDecrease_Array(old_s, new_s, j, start + 1, end); 
            
            calc {
                GhostSumRec(new_s, start, end);
              == new_s[start] + GhostSumRec(new_s, start + 1, end);
              // 应用 requires: new_s[start] == old_s[start] (因为 start != j)
              == old_s[start] + GhostSumRec(new_s, start + 1, end);
              // 应用归纳假设 (IH):
              == old_s[start] + (GhostSumRec(old_s, start + 1, end) - 1);
              // 重新组合
              == old_s[start] + GhostSumRec(old_s, start + 1, end) - 1;
              == GhostSumRec(old_s, start, end) - 1;
            }
        }
    }
}


// 辅助引理 (封装归纳引理 用于主方法调用)
lemma Lemma_SumDecrease(old_s: seq<nat>, new_s: seq<nat>, j: nat)
    requires 0 <= j < |old_s|
    requires |old_s| == |new_s|
    requires old_s[j] > 0
    requires new_s[j] == old_s[j] - 1
    requires forall k :: 0 <= k < |old_s| && k != j ==> new_s[k] == old_s[k]
    ensures GhostSum(new_s) == GhostSum(old_s) - 1 
{
    // 调用归纳引理来证明整个序列范围 [0, |old_s|)
    GhostSumDecrease_Array(old_s, new_s, j, 0, |old_s|);
}


// rooms[i] is the number of ghosts in room i
method BanishTheGhosts(rooms : array<nat>) 
    modifies rooms
    requires rooms.Length > 0
    ensures forall k :: 0 <= k < rooms.Length ==> rooms[k] == 0
{
    // Start with the room with the most ghosts
    var j := MostGhosts(rooms); 

    while rooms[j] > 0 // <-- 证明终止和正确性
        // 终止性：幽灵总数严格递减
        decreases GhostSum(rooms[..]) 
        
        // 索引边界：j 始终是有效的房间索引
        invariant 0 <= j < rooms.Length

        // 后置条件证明: 保证 j 始终是最大值索引
        invariant forall k :: 0 <= k < rooms.Length ==> rooms[j] >= rooms[k]

    {
        // 证明终止量递减
        
        // 捕获旧状态快照和索引
        ghost var old_rooms_seq := rooms[..];
        ghost var old_j := j;
        
        // Banished!
        rooms[j] := rooms[j] - 1; 
        
        // 证明新旧状态满足引理的前提条件

        // 证明除了 j 之外，其他房间幽灵数不变
        assert forall k :: 0 <= k < rooms.Length && k != old_j ==> rooms[k] == old_rooms_seq[k];
        // 证明在 j 处幽灵数严格减 1
        assert rooms[old_j] == old_rooms_seq[old_j] - 1;
        
        // 调用引理，证明总和减 1 (TotalGhosts 严格递减)
        Lemma_SumDecrease(old_rooms_seq, rooms[..], old_j);
        
        // See which room now has the most ghosts
        j := MostGhosts(rooms);
    }
}