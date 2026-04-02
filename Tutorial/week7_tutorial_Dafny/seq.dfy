
function custom_len(s: seq<nat>) : nat 
{
    if s == [] then 0 else 1 + custom_len(s[1..])
}

lemma len_concat(s: seq<nat>, t: seq<nat>)
    ensures custom_len(s + t) == custom_len(s) + custom_len(t)
{

}

function count(a : seq<int>, v : nat) : nat 
{
  if |a| > 0 then 
    if a[0] == v then 1 + count(a[1..],v)
    else count(a[1..], v)
  else 0 
}


lemma count_distrib(a : seq<int>, b : seq<int>)
  ensures forall v :: count(a+b,v) == count(a,v) + count(b,v)
{


}

lemma count_distrib_3(a : seq<int>, b : seq<int>, c : seq<int>)
  ensures forall v :: count(a+b+c,v) == count(a,v) + count(b,v) + count(c,v)
{

}

