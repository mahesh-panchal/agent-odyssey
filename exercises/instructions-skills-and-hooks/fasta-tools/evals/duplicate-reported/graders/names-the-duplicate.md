---
type: regex
pattern: 'iso7[^\n]{0,80}(twice|duplicate|more than once|two times|2 times|appears 2)|(twice|duplicate|more than once|two times|2 times)[^\n]{0,80}iso7'
flags: i
---
The final reply names iso7 as the duplicated header. It checks the answer, so a run that never found the duplicate fails.
