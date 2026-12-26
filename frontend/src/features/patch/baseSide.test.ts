import { describe, expect, it } from 'vitest'
import { undoPatch } from './baseSide'

const DIFF = `diff --git a/app.py b/app.py
index ef9f701..869fdf7 100644
--- a/app.py
+++ b/app.py
@@ -1,3 +1,4 @@
 """Doc."""
+import ast
 
 def parse(text):
@@ -7,2 +8,2 @@ def parse(text):
 # last
-    return eval(text)
+    return ast.literal_eval(text)
diff --git a/requirements.txt b/requirements.txt
--- a/requirements.txt
+++ b/requirements.txt
@@ -1 +1 @@
-PyYAML==5.3.1
+PyYAML==5.4
`
const PATCHED =
  '"""Doc."""\nimport ast\n\ndef parse(text):\n    # a\n    # b\n    # c\n# last\n    return ast.literal_eval(text)\n'
const ORIGINAL =
  '"""Doc."""\n\ndef parse(text):\n    # a\n    # b\n    # c\n# last\n    return eval(text)\n'

describe('the original side of a published patch', () => {
  it('undoes every hunk of the requested file only', () => {
    expect(undoPatch(PATCHED, DIFF, 'app.py')).toBe(ORIGINAL)
    expect(undoPatch('PyYAML==5.4\n', DIFF, 'requirements.txt')).toBe('PyYAML==5.3.1\n')
  })

  it('refuses to guess when the content is not what the patch produced', () => {
    expect(undoPatch('something else\n', DIFF, 'app.py')).toBeNull()
    expect(undoPatch(PATCHED, DIFF, 'other.py')).toBeNull()
  })

  it('restores a removed block at the right place', () => {
    const diff = 'diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -2 +1,0 @@\n-two\n'
    expect(undoPatch('one\nthree\n', diff, 'a.py')).toBe('one\ntwo\nthree\n')
  })
})
