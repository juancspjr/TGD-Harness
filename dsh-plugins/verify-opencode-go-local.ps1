# Red/green verification for the local opencode-go provider bundle.
# Read-only: it inspects the DSH profile and never prints credential values.
$ErrorActionPreference = "Stop"
$profile = Join-Path $env:USERPROFILE ".dsh\profiles\desktop"
$bundleName = "@local/dsh-opencode-go-local"
$fail = New-Object System.Collections.Generic.List[string]

$pkgPath = Join-Path $profile "package.json"
if (-not (Test-Path $pkgPath)) { $fail.Add("profile package.json missing: $pkgPath") } else {
  $pkg = Get-Content $pkgPath -Raw | ConvertFrom-Json
  $bundles = @($pkg.dsh.profile.bundles)
  if ($bundles -notcontains $bundleName) { $fail.Add("bundle not listed in profile: $bundleName") }
}

$installed = Join-Path $profile "node_modules\@local\dsh-opencode-go-local"
$patchPath = Join-Path $installed "cordis.patch.yml"
if (-not (Test-Path $patchPath)) { $fail.Add("installed bundle patch missing: $patchPath") } else {
  $patch = Get-Content $patchPath -Raw
  foreach ($needle in @("provider: opencode-go-local", "baseURL: http://localhost:20128/v1", "id: subq-savant-1.4-free", "apiKeyEnv: OPENCODE_GO_API_KEY")) {
    if ($patch -notmatch [regex]::Escape($needle)) { $fail.Add("patch missing: $needle") }
  }
}

if ($fail.Count -gt 0) {
  "RED: $($fail.Count) missing signal(s)"
  $fail | ForEach-Object { " - $_" }
  exit 1
}
"GREEN: bundle installed and local provider configuration present"
exit 0