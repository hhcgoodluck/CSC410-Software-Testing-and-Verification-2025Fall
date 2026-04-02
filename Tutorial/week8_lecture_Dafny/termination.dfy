/* Consider the following functions and their termination measures.
   Which recursive calls should Dafny accept?
 */

method foo(s : seq<nat>, x : nat) 
    decreases |s|, x
{
    if s == []{ 
        return; 
    }
    else 
        if x == 0 {
            // foo(s,x);
            // foo(s[1..],x);
            // foo(s[1..], x+1);
            // foo(s,x+1);
        } 
        else {
            // foo(s,x);
            // foo(s[1..],x);
            // foo(s[1..],x-1);
            // foo(s,x-1);
        }
}



method bar(s : seq<nat>, x : nat) 
    decreases x, |s|
{
    if s == []{ 
        return; 
    }
    else 
        if x == 0 {
            // bar(s,x);
            // bar(s[1..],x);
            // bar(s[1..], x+1);
            // bar(s,x+1);
        } 
        else {
            // bar(s,x);
            // bar(s[1..],x);
            // bar(s[1..],x-1);
            // bar(s,x-1);
        }
}

