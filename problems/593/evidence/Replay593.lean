/-
Driver for the kernel replay. `replayFromImports` is copied unchanged from Lean 4.35.0's own `LeanChecker.lean`
(Apache-2.0); only the module search is replaced by an explicit list, because leanchecker rescans all of Mathlib per call.
-/
import Lean.CoreM
import Lean.Replay
import Lean.Util.Path
open Lean

unsafe def replayFromImports (module : Name) : IO Unit := do
  let mFile ← findOLean module
  unless (← mFile.pathExists) do
    throw <| IO.userError s!"object file '{mFile}' of module {module} does not exist"
  -- Load all module data parts (exported, server, private)
  let mut fnames := #[mFile]
  let sFile := OLeanLevel.server.adjustFileName mFile
  if (← sFile.pathExists) then
    fnames := fnames.push sFile
    let pFile := OLeanLevel.private.adjustFileName mFile
    if (← pFile.pathExists) then
      fnames := fnames.push pFile
  let parts ← readModuleDataParts fnames
  if h : parts.size = 0 then throw <| IO.userError "failed to read module data" else
  let (mod, _) := parts[0]
  let (_, s) ← importModulesCore mod.imports |>.run
  let env ← finalizeImport s mod.imports {} 0 false false (isModule := true)
  let mut newConstants := {}
  -- Collect constants from last ("most private") part, which subsumes all prior ones
  for name in parts[parts.size-1].1.constNames, ci in parts[parts.size-1].1.constants do
    newConstants := newConstants.insert name ci
  discard <| env.toKernelEnv.replay newConstants
  env.freeRegions

unsafe def main (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let mut bad : UInt32 := 0
  for a in args do
    try replayFromImports a.toName; IO.println s!"ok {a}"
    catch e => bad := 1; IO.println s!"BAD {a} {e}"
    (← IO.getStdout).flush
  return bad
