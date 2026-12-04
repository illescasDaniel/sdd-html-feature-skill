# SkillEvaluator Validation Report

**Status:** ✅ PASSED
**Publication status:** ⚠️ INCOMPLETE
**Profile:** default
**Policy digest:** `sha256:64a069b8853f7123049a675d6853ef8d8b424792bb9a2a5157a73ec312f38ed4`
**Quality config:** packaged, `sha256:8cfcde6986c5657b9722d0faa3b1f7596cb1bda51c1d5412ce166611cb2808b6`, min score 70
**Generated:** December 04, 2026 at 11:28 AM UTC

## Summary

| Metric | Value |
|--------|-------|
| Validator Results | 13 |
| Validators Run | 13 |
| ✅ Passed | 13 |
| ❌ Failed | 0 |
| ⚠️ Incomplete | 0 |
| Total Issues | 8 unique findings (1 medium) / 8 occurrences / 8 raw records; 2 warnings without a finding |
| Duplicate Occurrences Reconciled | 0 |

## Finding Reconciliation

| Finding ID | Severity | Finding | Occurrences | Validators |
|------------|----------|---------|-------------|------------|
| `SEF-21bbdcb865e7b6ee6245` | MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SHOT&#95;TIMEOUT, text=True, errors="replace", check=False) | 1 | Security Scan |
| `SEF-14cdc6553b6554d8e65f` | LOW | Frontmatter field(s) outside the agentskills.io spec: permissions, version; agent harnesses do not pass them to the model | 1 | Schema &amp; Repository Governance |
| `SEF-187a6c070ba91bcde505` | LOW | Description has its trigger at characters 98-106; some harnesses show only the first ~60 characters in their skill list | 1 | Schema &amp; Repository Governance |
| `SEF-e5e5be5c9ae1c5ad7f97` | LOW | wire&#95;png.py contains magic numbers | 1 | SCRIPT&#95;LINT |
| `SEF-03e029934351881ba688` | INFO | opencode: Skill list and text are cached at startup; edits need a restart. | 1 | Harness Compatibility |
| `SEF-264b6076ffad203e2d8c` | INFO | hermes: 3 files outside references/, templates/, assets/ and scripts/ (agents) are left out of the skill's file list; the model finds them only if SKILL.md names their paths. | 1 | Harness Compatibility |
| `SEF-3661379ea9e5c1072875` | INFO | copilot-cli: New skills appear only after &#96;/skills reload&#96; or a restart; edits to existing skills apply at once. | 1 | Harness Compatibility |
| `SEF-e0623bdfb91d6bbb829f` | INFO | hermes: The skill list shows only the first ~60 chars of the description (57 + '...' in 0.16, a word boundary near 59 on main), and the trigger isn't in them. | 1 | Harness Compatibility |

## Quality Score

| Skill | Score | Grade | Type | Correctness | Discoverability | Reliability | Efficiency |
|-------|-------|-------|------|-------------|-----------------|-------------|------------|
| sdd-html-feature-beta-md | 100.0 | A | hybrid | 100.0 | 100.0 | 100.0 | 100.0 |

## Results

### ✅ Schema & Repository Governance
*Validate SKILL.md frontmatter and repository structure*

- [OK] **manifest_exists**: Found skill manifest: SKILL.md
- [OK] **frontmatter_valid**: Valid frontmatter for skill 'sdd-html-feature-beta-md'
- [OK] **folder_hierarchy**: Valid general skill structure: skills/sdd-html-feature-beta-md/
- [OK] **naming_convention**: Folder name 'sdd-html-feature-beta-md' follows kebab-case convention
- [OK] **line_count**: SKILL.md within line limit (109/500)
- [OK] **body_heading**: Body contains a top-level heading
- [OK] **body_recommended_section**: Found recommended section: '## Instructions' (or '## Usage')
- [OK] **body_recommended_section**: Found recommended section: '## Examples'
- [OK] **optional_files**: Found optional supporting files: agents, assets, references, scripts
- [OK] **name_consistency**: Directory name matches frontmatter: 'sdd-html-feature-beta-md'
- [OK] **author_format**: Valid author format: Daniel Illescas Romero <illescas.daniel@protonmail.com>

**Non-blocking findings: 2**

| Severity | Issue | Location |
|----------|-------|----------|
| [LOW] LOW | Description has its trigger at characters 98-106; some harnesses show only the first ~60 characters in their skill list | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |
| [LOW] LOW | Frontmatter field(s) outside the agentskills.io spec: permissions, version; agent harnesses do not pass them to the model | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. Description has its trigger at characters 98-106; some harnesses show only the first ~60 characters in their skill list**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `description_trigger`
- Finding ID: `SEF-187a6c070ba91bcde505`
- Occurrence ID: `SEO-956d737cbc450b5f0743`
- Fix: State when to use the skill within the first 60 characters

**2. Frontmatter field(s) outside the agentskills.io spec: permissions, version; agent harnesses do not pass them to the model**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `unknown_field`
- Finding ID: `SEF-14cdc6553b6554d8e65f`
- Occurrence ID: `SEO-0fc2374d3e2df7ad42cc`
- Fix: Remove them or move them under 'metadata'

</details>


### ✅ Semantic Version Validation
*Validate optional metadata.version labels and require strict bumps*

- [OK] **version_semver**: Valid semantic version: 0.2.0

### ✅ Security Scan
*Detect security vulnerabilities and PII/secrets*

- [OK] **skillspector**: Security scan completed - 1 advisory finding(s) (no critical/high issues)

**Non-blocking findings: 1**

| Severity | Issue | Location |
|----------|-------|----------|
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,<br>                              timeout=SHOT_TIMEOUT, text=True, errors="replace", check=False) | <code>scripts/wire_png.py:56</code> |

<details>
<summary>View Details</summary>

**1. Dangerous Code Execution: subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=SHOT_TIMEOUT, text=True, errors="replace", check=False)**
- File: `scripts/wire_png.py:56`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-21bbdcb865e7b6ee6245`
- Occurrence ID: `SEO-dad8313eaeb964b6c096`
- Content: `if out.exists():
        out.unlink()  # so a PNG left by...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

</details>


### ✅ PII Scan
*Detect PII and local identifiers*

- [OK] **pii_scan_start**: Scanning 12 files for PII
- [OK] **pii_detection**: No PII detected in 12 files (emails, SSNs, phone numbers, paths)

### ✅ License Compliance
*Validate license compliance for Skills, Rules, and Workflows*

- [OK] **license_compliance**: License compliance scan completed (allowed)

### ✅ Code Risk Analysis
*Static code analysis using Bandit and packaged Semgrep rules*

- [OK] **bandit**: Bandit: No security issues found

### ✅ Secrets Detection
*Detect hardcoded secrets, API keys, and credentials using Gitleaks*

- [OK] **gitleaks**: No secrets detected by Gitleaks

### ✅ Code Integrity & Hygiene
*Validate dead links, dependencies, and static Python test-file discovery*

- [OK] **symlink_boundaries**: No symlinks point outside the skill directory
- [OK] **dead_links_scan**: Checking 9 markdown files for dead links
- [OK] **dead_links**: All relative links valid in 9 markdown file(s)
- [OK] **dependencies**: No dependency files found (requirements.txt, pyproject.toml)
- [OK] **test_discovery**: No standard Python test-file candidates found; target tests were not executed and coverage was not measured. Consider adding tests.

### ✅ Dependency Vulnerability Audit
*Scan dependencies for CVE vulnerabilities using pip-audit and Safety*

- [OK] **dependency_file_discovery**: No dependency files found - vulnerability audit is not applicable

### ✅ Unicode Smuggling Detection
*Detect invisible Unicode characters and ASCII smuggling*

- [OK] **unicode_scan**: No invisible Unicode characters detected in 13 file(s)

### ✅ A QUALITY
*Skill quality scoring across Correctness (35%), Discoverability (25%), Reliability (25%), and Efficiency (15%)*

**Overall: 100.0/100 (Grade: A)** | Skill Type: hybrid

| Dimension | Score | Weight |
|-----------|-------|--------|
| Correctness | 100.0 | 35% |
| Discoverability | 100.0 | 25% |
| Reliability | 100.0 | 25% |
| Efficiency | 100.0 | 15% |

- [OK] **quality_score**: Score: 100.0/100 (Grade: A)

### ✅ SCRIPT_LINT
*AST-based code quality checks for skill scripts*

- All checks passed

**Non-blocking findings: 1**

| Severity | Issue | Location |
|----------|-------|----------|
| [LOW] LOW | wire_png.py contains magic numbers | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/scripts/wire_png.py</code> |

<details>
<summary>View Details</summary>

**1. wire_png.py contains magic numbers**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/scripts/wire_png.py`
- Check: `magic_numbers`
- Finding ID: `SEF-e5e5be5c9ae1c5ad7f97`
- Occurrence ID: `SEO-b8c2b2489da64e2c84cf`
- Fix: Extract magic numbers to named constants

</details>


### ✅ Harness Compatibility
*Advisory: whether each agent harness loads, degrades or drops the skill*

- [OK] **harness_profile_evaluation**: Completed 7 harness profile evaluation(s) across 1 skill(s).

**Non-blocking findings: 4**

| Severity | Issue | Location |
|----------|-------|----------|
| [INFO] INFO | copilot-cli: New skills appear only after &#96;/skills reload&#96; or a restart; edits to existing skills apply at once. | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |
| [INFO] INFO | hermes: The skill list shows only the first ~60 chars of the description (57 + '...' in 0.16, a word boundary near 59 on main), and the trigger isn't in them. | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |
| [INFO] INFO | hermes: 3 files outside references/, templates/, assets/ and scripts/ (agents) are left out of the skill's file list; the model finds them only if SKILL.md names their paths. | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |
| [INFO] INFO | opencode: Skill list and text are cached at startup; edits need a restart. | <code>/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. copilot-cli: New skills appear only after `/skills reload` or a restart; edits to existing skills apply at once.**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `CP-RELOAD`
- Finding ID: `SEF-3661379ea9e5c1072875`
- Occurrence ID: `SEO-09ffae06efe2202e68dd`

**2. hermes: The skill list shows only the first ~60 chars of the description (57 + '...' in 0.16, a word boundary near 59 on main), and the trigger isn't in them.**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `HM-DESC-60`
- Finding ID: `SEF-e0623bdfb91d6bbb829f`
- Occurrence ID: `SEO-eb3fe2972581347ea4cc`
- Fix: Put the trigger ("Use when …") in the first 57 characters.

**3. hermes: 3 files outside references/, templates/, assets/ and scripts/ (agents) are left out of the skill's file list; the model finds them only if SKILL.md names their paths.**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `HM-LINKED-LAYOUT`
- Finding ID: `SEF-264b6076ffad203e2d8c`
- Occurrence ID: `SEO-27e2f5013815df062a39`
- Fix: Move supporting files under references/, templates/, assets/ or scripts/.

**4. opencode: Skill list and text are cached at startup; edits need a restart.**
- File: `/tmp/se-final-aRiX/skills/sdd-html-feature-beta-md/SKILL.md`
- Check: `OC-RELOAD`
- Finding ID: `SEF-03e029934351881ba688`
- Occurrence ID: `SEO-a1d999c6e86297c57ba6`

</details>


---
*Generated by SkillEvaluator*