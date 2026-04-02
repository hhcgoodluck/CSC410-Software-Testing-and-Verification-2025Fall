
function custom_len(s: seq<nat>) : nat 
{
    if s == [] then 0 else 1 + custom_len(s[1..])
}

lemma len_concat(s: seq<nat>, t: seq<nat>)
    ensures custom_len(s + t) == custom_len(s) + custom_len(t)
{
    if s == [] {
        assert s + t == t;
    } else {
        // s == [x]+s'
        var s' := s[1..];
        calc == {
            custom_len(s + t);
            { assert (s+t)[1..] == s'+t;}
            1 + custom_len(s'+t);
        }
    }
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
    forall v:nat
     ensures count(a+b,v) == count(a,v) + count(b,v)
    {
        if (a==[]) {
            calc {
                count(a + b,v);
                ==
                {assert a+b==b;}
                count(b,v);
                ==
                0 + count(b,v);
                ==
                {assert count(a,v) == 0;}
                count(a,v) + count(b,v);
            }
        }
        else { // a = [x,..]
            var x := a[0];

            // The count of v in the rest a+b, corresponding to the IH
            var ih_val := count(a[1..]+b,v);
            // invoke the IH
            count_distrib(a[1..],b);
            // assert the IH 
            assert ih_val == count(a[1..],v) + count(b,v);

            calc {
                count(a+b,v);
                ==
                {assert a + b == [x] + (a[1..] + b);}
                count([x] + (a[1..] + b), v); 
                == 
                if x == v then 1 + ih_val else ih_val;
                ==
                if x == v then 1 + count(a[1..],v) + count(b,v) else count(a[1..],v) + count(b,v);
            }
        }
    }

}

lemma count_distrib_3(a : seq<int>, b : seq<int>, c : seq<int>)
  ensures forall v :: count(a+b+c,v) == count(a,v) + count(b,v) + count(c,v)
{
  count_distrib(a,b);
  count_distrib(a+b,c);
}

