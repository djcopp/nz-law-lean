import NzLaw.Kernel.Basic

/-!
# Faults

Every fault has a kind, which places it in one of five families (the families of lexifina/lean-us-law, so results can
be compared across jurisdictions). Each family answers one question a reader asks of a fault:

* **reference**: does the citation lead where it should? It cites something that does not exist (`danglingRef`),
  something repealed or revoked (`refToInactive`), or something that exists but cannot be the one meant, including a
  designation at the wrong level ("section 123(d)" for 123(1)(d)) (`wrongReference`);
* **numbering**: is the instrument's own numbering sound? (`duplicateDesignation`, `designationGap`);
* **wording**: are the words as meant? A slip whose meaning is still clear (`wrongWord`, `missingWord`, `extraWord`,
  `punctuation`, `figureSlip`);
* **logic**: read as meant, does the law work? (`contradiction`, `gap`, `impossibleRule`, `circular`,
  `conflictingDefinition`, `invertedRule`);
* **outdated**: has the law been overtaken? (`expired`, `staleName`).

How a fault is known is its `basis`. A `proved` fault carries `Evidence` from the official structure that the kernel
checks (`Evidence.check`, by `decide`). A `mechanical` fault was found by a check of the structure and judged on a
reading of the words, without a proof. A `reading` fault was found by reading the words and kept only when a second,
independent reading confirmed it. Neither of the last two carries a proof, and neither is ever marked proved.
-/

namespace NzLaw

inductive Family where
  | reference | numbering | wording | logic | outdated
  deriving DecidableEq, Repr, Inhabited

inductive FaultKind where
  | danglingRef | refToInactive | wrongReference
  | duplicateDesignation | designationGap
  | wrongWord | missingWord | extraWord | punctuation | figureSlip
  | contradiction | gap | impossibleRule | circular | conflictingDefinition | invertedRule
  | expired | staleName
  deriving DecidableEq, Repr, Inhabited

def FaultKind.family : FaultKind → Family
  | .danglingRef | .refToInactive | .wrongReference => .reference
  | .duplicateDesignation | .designationGap => .numbering
  | .wrongWord | .missingWord | .extraWord | .punctuation | .figureSlip => .wording
  | .contradiction | .gap | .impossibleRule | .circular | .conflictingDefinition | .invertedRule => .logic
  | .expired | .staleName => .outdated

inductive Basis where
  | proved | mechanical | reading
  deriving DecidableEq, Repr, Inhabited

/-- Whether the parentheses of some characters fail to balance: outside quotation marks (“...”), a parenthesis
closes that was never opened, or one is left open. `q`: inside a quotation; `d`: the depth. -/
def parensUnbalanced : List Char → Bool → Nat → Bool
  | [], _, d => d != 0
  | c :: cs, true, d => if c = '”' then parensUnbalanced cs false d else parensUnbalanced cs true d
  | c :: cs, false, d =>
    if c = '“' then parensUnbalanced cs true d
    else if c = '(' then parensUnbalanced cs false (d + 1)
    else if c = ')' then (match d with | 0 => true | d + 1 => parensUnbalanced cs false d)
    else parensUnbalanced cs false d

/-- The characters of a designation with each letter l read as the numeral 1 ("lA" ↦ "1A"). -/
def lToOne (cs : List Char) : List Char := cs.map (fun c => if c = 'l' then '1' else c)

/-- `b` ends with "/" followed by `a`: the designation `a` sits one or more levels further down, at `b`. -/
def endsBelow (a b : List Char) : Bool :=
  let n := a.length + 1
  b.length > n && b.drop (b.length - n) == '/' :: a

inductive Evidence where
  /-- the cited subdivision does not exist in the unit -/
  | missing (u : Unit) (path : String)
  /-- the cited unit or subdivision exists and is not in force -/
  | inactive (u : Unit) (path : String)
  /-- the cited unit does not exist in the instrument -/
  | absent (i : Instrument) (id : String)
  /-- the words cite `said`, which the unit does not have, and one designation of it is at the wrong level: the unit
  has `fits`, in force, which is `said` placed further down ("d" cited, "1/d" exists) -/
  | levelSlip (u : Unit) (said fits : List Char)
  /-- the words cite `said`, which the unit does not have; read with each letter l as the numeral 1, it is `fits`,
  which the unit has in force -/
  | lookalike (u : Unit) (said fits : List Char)
  /-- the parentheses of `chars` do not balance; `chars` are the fault's words, the subdivision's own words in full -/
  | parens (chars : List Char)
  deriving Repr

def Evidence.check : Evidence → Bool
  | .missing u p => !(u.has p)
  | .inactive u p => u.has p && !(u.live p)
  | .absent i id => i.lacks id
  | .levelSlip u said fits =>
      !(u.has (String.ofList said)) && u.live (String.ofList fits) && endsBelow said fits
  | .lookalike u said fits =>
      !(u.has (String.ofList said)) && u.live (String.ofList fits) && lToOne said == fits
  | .parens cs => parensUnbalanced cs false 0

/-- A fault: its id (stable while the fault stands), kind, basis, the provision as cited, the exact words it rests on,
what is wrong, and for a proved fault the evidence the kernel checks. -/
structure Fault where
  id : String
  kind : FaultKind
  basis : Basis
  citation : String
  words : String
  explanation : String
  evidence : Option Evidence := none

/-- A fault is certified when it is proved and its evidence checks, or it is a reading fault (no claim of proof). -/
def Fault.certified (f : Fault) : Bool :=
  match f.basis, f.evidence with
  | .proved, some e => e.check
  | .proved, none => false
  | _, none => true
  | _, some _ => false

end NzLaw
