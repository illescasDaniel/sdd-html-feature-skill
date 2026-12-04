# SkillEvaluator Validation Report

**Status:** ✅ PASSED
**Publication status:** ⚠️ INCOMPLETE
**Profile:** default
**Policy digest:** `sha256:d6814408ffd434b89f6a64b1c8ec24fbedb7ad26fb4f27d01b11b27f97af245b`
**Quality config:** packaged, `sha256:298ff2bf62132c8154217b7aa59fc1fd04f28cf75372f55620a2cbcd951d6549`, min score 70
**Generated:** December 04, 2026 at 11:07 AM UTC

## Summary

| Metric | Value |
|--------|-------|
| Validator Results | 12 |
| Validators Run | 12 |
| ✅ Passed | 12 |
| ❌ Failed | 0 |
| ⚠️ Incomplete | 0 |
| Total Issues | 2 unique findings (1 medium) / 2 occurrences / 2 raw records; 1 warning without a finding |
| Duplicate Occurrences Reconciled | 0 |

## Finding Reconciliation

| Finding ID | Severity | Finding | Occurrences | Validators |
|------------|----------|---------|-------------|------------|
| `SEF-404b505165dd57a513a3` | MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=int(SHOT&#95;TIMEOUT), text=True) | 1 | Security Scan |
| `SEF-eb1c8ad8ca1cb29d78a5` | INFO | SkillSpector inspected all 14 bundled file(s). 1 missing-reference caveat(s) remain; review referenced paths at SKILL.md:31. Referenced targets were not verified; the scanner's original partial status is retained. | 1 | Security Scan |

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
- [OK] **line_count**: SKILL.md within line limit (108/500)
- [OK] **body_heading**: Body contains a top-level heading
- [OK] **body_recommended_section**: Found recommended section: '## Instructions' (or '## Usage')
- [OK] **body_recommended_section**: Found recommended section: '## Examples'
- [OK] **optional_files**: Found optional supporting files: agents, assets, references, scripts
- [OK] **name_consistency**: Directory name matches frontmatter: 'sdd-html-feature-beta-md'
- [OK] **author_format**: Valid author format: Daniel Illescas Romero <illescas.daniel@protonmail.com>

### ✅ Semantic Version Validation
*Validate optional metadata.version labels and require strict bumps*

- [OK] **version_semver**: Valid semantic version: 0.2.0

### ✅ Security Scan
*Detect security vulnerabilities and PII/secrets*

- [OK] **skillspector**: Security scan completed - 1 advisory finding(s) (no critical/high issues)

**Non-blocking findings: 2**

| Severity | Issue | Location |
|----------|-------|----------|
| [INFO] INFO | SkillSpector inspected all 14 bundled file(s). 1 missing-reference caveat(s) remain; review referenced paths at SKILL.md:31. Referenced targets were not verified; the scanner's original partial status is retained. | <code>SKILL.md:31</code> |
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=int(SHOT_TIMEOUT), text=True) | <code>scripts/wire_png.py:53</code> |

<details>
<summary>View Details</summary>

**1. SkillSpector inspected all 14 bundled file(s). 1 missing-reference caveat(s) remain; review referenced paths at SKILL.md:31. Referenced targets were not verified; the scanner's original partial status is retained.**
- File: `SKILL.md:31`
- Check: `skillspector_reference_caveats`
- Finding ID: `SEF-eb1c8ad8ca1cb29d78a5`
- Occurrence ID: `SEO-d2294de9ecfe948a2cb8`
- Fix: Review the referenced paths; only files bundled in this skill were inspected.

**2. Dangerous Code Execution: subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=int(SHOT_TIMEOUT), text=True)**
- File: `scripts/wire_png.py:53`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-404b505165dd57a513a3`
- Occurrence ID: `SEO-3e724de186b7ef5e0516`
- Content: `cmd = [browser, "--headless", "--no-sandbox", "--hide-scr...`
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

- [OK] **lint**: All 3 script(s) passed lint checks

---
*Generated by SkillEvaluator*