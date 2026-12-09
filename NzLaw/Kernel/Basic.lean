/-!
# The kernel: provisions, places, references

Everything in `NzLaw` rests on these definitions. The generated modules state each instrument of the corpus as data
(`Unit`, `Instrument`), every cross-reference read from its words (`Ref`), and every fault found (`Fault`, in
`Fault.lean`). The theorems beside the data are checked by Lean's kernel with `decide`.

What a theorem here establishes, and what it does not:
* `Ref.ok` theorems: each cross-reference read from the official text names a provision that exists and is in force in
  the official structure (`Ref.ok_sound`). A reference that fails is not in these lists: it is a `Fault` with its own
  certificate, or (when a savings or transitional clause names a provision as it stood before its repeal) it is in a
  `historic` list, whose theorem proves only that the provision cited exists in the structure.
* The theorems do not prove that the parser read the words right. Every fault quotes the words, for a reader to check.

A place (`Loc`) carries the position of its subdivision in the unit's list, so the kernel checks one entry instead of
searching; `Loc.valid_has` and `Loc.inForce_live` show the check at the position implies the search.

Design follows lexifina/lean-us-law (CC0), adapted to New Zealand legislation as published by the Parliamentary Counsel
Office.
-/

namespace NzLaw

/-- Status of a provision as the PCO reprint records it (`deletion-status`). -/
inductive Status where
  | inForce | repealed | revoked | expired
  deriving DecidableEq, Repr, Inhabited

/-- A unit of an instrument: a section, a regulation, a clause of a schedule, a schedule with no clauses, or a
regulation's making statement. `subs` lists every subdivision below it as a path ("2/a/i" is (2)(a)(i); a definition
is "def[term]") with its status; a subdivision under one not in force is itself not in force. -/
structure Unit where
  id : String
  status : Status
  subs : List (String × Status)
  deriving Repr, Inhabited

namespace Unit

/-- The subdivision `path` exists ("" is the unit itself). -/
def has (u : Unit) (path : String) : Bool :=
  path == "" || u.subs.any (fun x => x.1 == path)

/-- The subdivision `path` exists and is in force. -/
def live (u : Unit) (path : String) : Bool :=
  u.status == .inForce && (path == "" || u.subs.any (fun x => x.1 == path && x.2 == .inForce))

theorem live_has {u : Unit} {p : String} (h : u.live p = true) : u.has p = true := by
  unfold live at h
  unfold has
  simp only [Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, List.any_eq_true] at h ⊢
  obtain ⟨_, h | ⟨x, hx, hx2⟩⟩ := h
  · exact Or.inl h
  · exact Or.inr ⟨x, hx, hx2.1⟩

end Unit

/-- An instrument: an Act, or regulations or an order made under one. -/
structure Instrument where
  key : String
  title : String
  units : List Unit
  deriving Repr, Inhabited

/-- No unit of the instrument has the identifier `id`. -/
def Instrument.lacks (i : Instrument) (id : String) : Bool :=
  !(i.units.any (fun u => u.id == id))

/-- The entry at position `i` (from 0). -/
def nth : List (String × Status) → Nat → Option (String × Status)
  | [], _ => none
  | x :: _, 0 => some x
  | _ :: xs, n + 1 => nth xs n

theorem nth_mem : ∀ (l : List (String × Status)) (i : Nat) (x : String × Status), nth l i = some x → x ∈ l
  | [], _, _, h => by simp [nth] at h
  | y :: ys, 0, x, h => by
      simp only [nth, Option.some.injEq] at h
      subst h
      exact List.mem_cons.2 (Or.inl rfl)
  | y :: ys, i + 1, x, h => by
      simp only [nth] at h
      exact List.mem_cons.2 (Or.inr (nth_mem ys i x h))

/-- A place in the law: a unit, a subdivision path ("" for the unit itself), and the path's position in the unit's
list (`none` for the unit itself). -/
structure Loc where
  unit : Unit
  path : String
  idx : Option Nat
  deriving Repr, Inhabited

namespace Loc

/-- The place exists: the unit itself, or the subdivision found at its position. -/
def valid (l : Loc) : Bool :=
  match l.idx with
  | none => l.path == ""
  | some i =>
    match nth l.unit.subs i with
    | some x => x.1 == l.path
    | none => false

/-- The place exists and is in force. -/
def inForce (l : Loc) : Bool :=
  l.unit.status == .inForce &&
  match l.idx with
  | none => l.path == ""
  | some i =>
    match nth l.unit.subs i with
    | some x => x.1 == l.path && x.2 == .inForce
    | none => false

theorem valid_has {l : Loc} (h : l.valid = true) : l.unit.has l.path = true := by
  obtain ⟨s, p, i⟩ := l
  cases i with
  | none =>
    simp only [valid, beq_iff_eq] at h
    simp [Unit.has, h]
  | some i =>
    simp only [valid] at h
    cases hx : nth s.subs i with
    | none => simp [hx] at h
    | some x =>
      simp only [hx, beq_iff_eq] at h
      simp only [Unit.has, Bool.or_eq_true, List.any_eq_true, beq_iff_eq]
      exact Or.inr ⟨x, nth_mem _ _ _ hx, h⟩

theorem inForce_live {l : Loc} (h : l.inForce = true) : l.unit.live l.path = true := by
  obtain ⟨s, p, i⟩ := l
  simp only [inForce, Bool.and_eq_true] at h
  obtain ⟨hs, h⟩ := h
  cases i with
  | none =>
    simp only [beq_iff_eq] at h
    simp only [Unit.live, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq] at hs ⊢
    exact ⟨hs, Or.inl h⟩
  | some i =>
    cases hx : nth s.subs i with
    | none => simp [hx] at h
    | some x =>
      simp only [hx, Bool.and_eq_true, beq_iff_eq] at h
      simp only [Unit.live, Bool.and_eq_true, Bool.or_eq_true, List.any_eq_true, beq_iff_eq] at hs ⊢
      exact ⟨hs, Or.inr ⟨x, nth_mem _ _ _ hx, h⟩⟩

end Loc

/-- A cross-reference read from the words at `src`, naming `dst`. -/
structure Ref where
  src : Loc
  dst : Loc
  deriving Repr, Inhabited

/-- A reference is sound when the citing place exists and the cited one exists and is in force. -/
def Ref.ok (r : Ref) : Bool := r.src.valid && r.dst.inForce

/-- A historical reference (a savings clause naming a provision as it was) is sound when both places exist. -/
def Ref.exists (r : Ref) : Bool := r.src.valid && r.dst.valid

theorem Ref.ok_sound {r : Ref} (h : r.ok = true) :
    r.src.unit.has r.src.path = true ∧ r.dst.unit.live r.dst.path = true := by
  simp only [Ref.ok, Bool.and_eq_true] at h
  exact ⟨Loc.valid_has h.1, Loc.inForce_live h.2⟩

theorem Ref.all_sound {rs : List Ref} (h : rs.all Ref.ok = true) :
    ∀ r ∈ rs, r.src.unit.has r.src.path = true ∧ r.dst.unit.live r.dst.path = true := by
  intro r hr
  exact Ref.ok_sound (List.all_eq_true.1 h r hr)

end NzLaw
