# SkillEvaluator Validation Report

**Status:** ✅ PASSED
**Publication status:** ⚠️ INCOMPLETE
**Profile:** default
**Policy digest:** `sha256:d6814408ffd434b89f6a64b1c8ec24fbedb7ad26fb4f27d01b11b27f97af245b`
**Quality config:** packaged, `sha256:298ff2bf62132c8154217b7aa59fc1fd04f28cf75372f55620a2cbcd951d6549`, min score 70
**Generated:** December 03, 2026 at 05:14 PM UTC

## Summary

| Metric | Value |
|--------|-------|
| Validator Results | 12 |
| Validators Run | 12 |
| ✅ Passed | 12 |
| ❌ Failed | 0 |
| ⚠️ Incomplete | 0 |
| Total Issues | 6 unique findings (4 medium) / 6 occurrences / 6 raw records; 1 warning without a finding |
| Duplicate Occurrences Reconciled | 0 |

## Finding Reconciliation

| Finding ID | Severity | Finding | Occurrences | Validators |
|------------|----------|---------|-------------|------------|
| `SEF-6d68dab37ccc357a6814` | MEDIUM | Instructions don't mention 'run&#95;script' | 1 | QUALITY |
| `SEF-8e1fcdbf37b720508663` | MEDIUM | MCP Least Privilege: Without declared permissions the skill's intent is opaque and cannot be validated. | 1 | Security Scan |
| `SEF-9012072f272a9be51944` | MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True) | 1 | Security Scan |
| `SEF-a89707563763813e285f` | MEDIUM | Data Flow: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True) | 1 | Security Scan |
| `SEF-0ac7212f63c45efc7584` | LOW | md&#95;render.py contains magic numbers | 1 | SCRIPT&#95;LINT |
| `SEF-e5e5be5c9ae1c5ad7f97` | LOW | wire&#95;png.py contains magic numbers | 1 | SCRIPT&#95;LINT |

## Quality Score

| Skill | Score | Grade | Type | Correctness | Discoverability | Reliability | Efficiency |
|-------|-------|-------|------|-------------|-----------------|-------------|------------|
| sdd-html-feature-skill-md | 96.5 | A | hybrid | 90.0 | 100.0 | 100.0 | 100.0 |

## Results

### ✅ Schema & Repository Governance
*Validate SKILL.md frontmatter and repository structure*

- [OK] **manifest_exists**: Found skill manifest: SKILL.md
- [OK] **frontmatter_valid**: Valid frontmatter for skill 'sdd-html-feature-skill-md'
- [OK] **folder_hierarchy**: Valid general skill structure: skills/sdd-html-feature-skill-md/
- [OK] **naming_convention**: Folder name 'sdd-html-feature-skill-md' follows kebab-case convention
- [OK] **line_count**: SKILL.md within line limit (91/500)
- [OK] **body_heading**: Body contains a top-level heading
- [OK] **body_recommended_section**: Found recommended section: '## Instructions' (or '## Usage')
- [OK] **body_recommended_section**: Found recommended section: '## Examples'
- [OK] **optional_files**: Found optional supporting files: assets, references, scripts
- [OK] **name_consistency**: Directory name matches frontmatter: 'sdd-html-feature-skill-md'
- [OK] **author_format**: Valid author format: Daniel Illescas Romero <illescas.daniel@protonmail.com>

### ✅ Semantic Version Validation
*Validate optional metadata.version labels and require strict bumps*

- [OK] **version_semver**: Valid semantic version: 0.1.0

### ✅ Security Scan
*Detect security vulnerabilities and PII/secrets*

- [OK] **skillspector**: Security scan completed - 3 advisory finding(s) (no critical/high issues)

**Non-blocking findings: 3**

| Severity | Issue | Location |
|----------|-------|----------|
| [MED] MEDIUM | MCP Least Privilege: Without declared permissions the skill's intent is opaque and cannot be validated. | <code>SKILL.md:1</code> |
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True) | <code>scripts/wire_png.py:45</code> |
| [MED] MEDIUM | Data Flow: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True) | <code>scripts/wire_png.py:45</code> |

<details>
<summary>View Details</summary>

**1. MCP Least Privilege: Without declared permissions the skill's intent is opaque and cannot be validated.**
- File: `SKILL.md:1`
- Check: `Unknown (LP3)`
- Finding ID: `SEF-8e1fcdbf37b720508663`
- Occurrence ID: `SEO-c04b8c5539e90a8aac9b`
- Fix: Without declared permissions the skill's intent is opaque and cannot be validated. Declare the skill's tool scope: for Claude Code / Agent Skills SKILL.md, list the tools the skill may invoke in the 'allowed-tools' frontmatter field; for MCP server manifests, add a 'permissions' list naming the required capabilities.

**2. Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True)**
- File: `scripts/wire_png.py:45`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-9012072f272a9be51944`
- Occurrence ID: `SEO-f790ae38ef1c27b55a8f`
- Content: `cmd = [browser, "--headless", "--no-sandbox", "--hide-scr...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

**3. Data Flow: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90, text=True)**
- File: `scripts/wire_png.py:45`
- Check: `Tainted flow: 'cmd' from os.environ.get (line 39, credential/environment) → subprocess.run (code execution) (TT2)`
- Finding ID: `SEF-a89707563763813e285f`
- Occurrence ID: `SEO-7f05c46f33e4e8ff27f4`
- Content: `cmd = [browser, "--headless", "--no-sandbox", "--hide-scr...`
- Fix: Data from a source is assigned to a variable that is later passed to a sink, creating a variable-mediated taint flow. Validate tainted variables before passing them to sinks. Use allowlists, type checks, or sanitization functions on data from external sources.

</details>


### ✅ PII Scan
*Detect PII and local identifiers*

- [OK] **pii_scan_start**: Scanning 6 files for PII
- [OK] **pii_detection**: No PII detected in 6 files (emails, SSNs, phone numbers, paths)

### ✅ License Compliance
*Validate license compliance for Skills, Rules, and Workflows*

- [OK] **license_compliance**: License compliance scan completed (allowed)

### ✅ Code Risk Analysis
*Static code analysis using Bandit and packaged Semgrep rules*

- [OK] **bandit**: Bandit: No security issues found
- [OK] **semgrep**: Semgrep: No security issues found

### ✅ Secrets Detection
*Detect hardcoded secrets, API keys, and credentials using Gitleaks*

- [OK] **gitleaks**: No secrets detected by Gitleaks

### ✅ Code Integrity & Hygiene
*Validate dead links, dependencies, and static Python test-file discovery*

- [OK] **dead_links_scan**: Checking 3 markdown files for dead links
- [OK] **dead_links**: All relative links valid in 3 markdown file(s)
- [OK] **dependencies**: No dependency files found (requirements.txt, pyproject.toml)
- [OK] **test_discovery**: No standard Python test-file candidates found; target tests were not executed and coverage was not measured. Consider adding tests.

### ✅ Dependency Vulnerability Audit
*Scan dependencies for CVE vulnerabilities using pip-audit and Safety*

- [OK] **dependency_file_discovery**: No dependency files found - vulnerability audit is not applicable

### ✅ Unicode Smuggling Detection
*Detect invisible Unicode characters and ASCII smuggling*

- [OK] **unicode_scan**: No invisible Unicode characters detected in 7 file(s)

### ✅ A QUALITY
*Skill quality scoring across Correctness (35%), Discoverability (25%), Reliability (25%), and Efficiency (15%)*

**Overall: 96.5/100 (Grade: A)** | Skill Type: hybrid

| Dimension | Score | Weight |
|-----------|-------|--------|
| Correctness | 90.0 | 35% |
| Discoverability | 100.0 | 25% |
| Reliability | 100.0 | 25% |
| Efficiency | 100.0 | 15% |

- [OK] **quality_score**: Score: 96.5/100 (Grade: A)

**Non-blocking findings: 1**

| Severity | Issue | Location |
|----------|-------|----------|
| [MED] MEDIUM | Instructions don't mention 'run_script' | <code>/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. Instructions don't mention 'run_script'**
- File: `/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/SKILL.md`
- Check: `quality_correctness`
- Finding ID: `SEF-6d68dab37ccc357a6814`
- Occurrence ID: `SEO-372cbb2a0312fb733f08`
- Fix: Add explicit run_script() call examples

</details>


### ✅ SCRIPT_LINT
*AST-based code quality checks for skill scripts*

- All checks passed

**Non-blocking findings: 2**

| Severity | Issue | Location |
|----------|-------|----------|
| [LOW] LOW | md_render.py contains magic numbers | <code>/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/scripts/md_render.py</code> |
| [LOW] LOW | wire_png.py contains magic numbers | <code>/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/scripts/wire_png.py</code> |

<details>
<summary>View Details</summary>

**1. md_render.py contains magic numbers**
- File: `/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/scripts/md_render.py`
- Check: `magic_numbers`
- Finding ID: `SEF-0ac7212f63c45efc7584`
- Occurrence ID: `SEO-0efdf7005f6b1a842713`
- Fix: Extract magic numbers to named constants

**2. wire_png.py contains magic numbers**
- File: `/tmp/sdd-eval/md7/skills/sdd-html-feature-skill-md/scripts/wire_png.py`
- Check: `magic_numbers`
- Finding ID: `SEF-e5e5be5c9ae1c5ad7f97`
- Occurrence ID: `SEO-5507c43dd5393675d7fa`
- Fix: Extract magic numbers to named constants

</details>


---
*Generated by SkillEvaluator*