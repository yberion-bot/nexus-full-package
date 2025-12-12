#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Automated Git initialization and push script for Hyve VM/UCK starter.
.DESCRIPTION
    Initializes a local git repo, stages all files, commits with version tag,
    configures remote, and pushes to GitHub in one operation.
.PARAMETER GitRemoteUrl
    The GitHub repository URL (e.g., https://github.com/yberion-bot/-githealth-current-version.git)
.PARAMETER CommitMessage
    Custom commit message (default: "Initial commit: Hyve VM v2.1 with UCK kernel, auto-commit watcher, and GitHub API integration")
.PARAMETER Branch
    Target branch name (default: main)
.EXAMPLE
    .\scripts\git_init_push.ps1 -GitRemoteUrl "https://github.com/yberion-bot/-githealth-current-version.git"
#>

param(
    [Parameter(Mandatory=$true, HelpMessage="GitHub repository URL")]
    [string]$GitRemoteUrl,
    
    [Parameter(Mandatory=$false)]
    [string]$CommitMessage = "Initial commit: Hyve VM v2.1 with UCK kernel, auto-commit watcher, and GitHub API integration",
    
    [Parameter(Mandatory=$false)]
    [string]$Branch = "main"
)

# Get the workspace root (parent of scripts folder)
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

Write-Host "[Yberion] Git Initialization and Push Script" -ForegroundColor Cyan
Write-Host "[Yberion] Repository Root: $RepoRoot" -ForegroundColor Cyan
Write-Host "[Yberion] Remote URL: $GitRemoteUrl" -ForegroundColor Cyan
Write-Host "[Yberion] Branch: $Branch" -ForegroundColor Cyan
Write-Host ""

# Step 1: Initialize git repo (if not already initialized)
Write-Host "[Yberion] Step 1: Initializing git repository..." -ForegroundColor Yellow
if (Test-Path "$RepoRoot\.git") {
    Write-Host "  ✓ Git repository already initialized" -ForegroundColor Green
} else {
    Push-Location $RepoRoot
    git init | Out-Null
    git config user.email "noreply@yberion.local"
    git config user.name "Yberion Starter"
    Pop-Location
    Write-Host "  ✓ Git repository initialized" -ForegroundColor Green
}

# Step 2: Check git status
Write-Host "[Yberion] Step 2: Checking git status..." -ForegroundColor Yellow
Push-Location $RepoRoot
$Status = git status --porcelain
if ([string]::IsNullOrEmpty($Status)) {
    Write-Host "  ⚠ No changes to commit" -ForegroundColor Yellow
    Pop-Location
    exit 0
}
Write-Host "  ✓ Found $($Status.Split([Environment]::NewLine).Count) file(s) to stage" -ForegroundColor Green

# Step 3: Stage all files
Write-Host "[Yberion] Step 3: Staging all files..." -ForegroundColor Yellow
git add . | Out-Null
$StagedCount = (git diff --cached --name-only).Count
Write-Host "  ✓ Staged $StagedCount file(s)" -ForegroundColor Green

# Step 4: Commit
Write-Host "[Yberion] Step 4: Creating commit..." -ForegroundColor Yellow
git commit -m "$CommitMessage" | Out-Null
$CommitHash = git rev-parse --short HEAD
Write-Host "  ✓ Commit created: $CommitHash" -ForegroundColor Green

# Step 5: Configure remote
Write-Host "[Yberion] Step 5: Configuring remote..." -ForegroundColor Yellow
$RemoteExists = git remote get-url origin 2>$null
if ($RemoteExists) {
    Write-Host "  ℹ Removing existing remote" -ForegroundColor Cyan
    git remote remove origin
}
git remote add origin $GitRemoteUrl
Write-Host "  ✓ Remote configured: $GitRemoteUrl" -ForegroundColor Green

# Step 6: Rename branch to target branch (if not main)
Write-Host "[Yberion] Step 6: Setting branch name..." -ForegroundColor Yellow
git branch -M $Branch
Write-Host "  ✓ Branch set to: $Branch" -ForegroundColor Green

# Step 7: Push to remote
Write-Host "[Yberion] Step 7: Pushing to remote..." -ForegroundColor Yellow
try {
    git push -u origin $Branch 2>&1 | ForEach-Object {
        Write-Host "  $_" -ForegroundColor Gray
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Push successful" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Push failed with exit code $LASTEXITCODE" -ForegroundColor Red
        Pop-Location
        exit 1
    }
} catch {
    Write-Host "  ✗ Push error: $_" -ForegroundColor Red
    Pop-Location
    exit 1
}

# Step 8: Create and push tag
Write-Host "[Yberion] Step 8: Creating initialization tag..." -ForegroundColor Yellow
$TagName = "init-v2.1-$(Get-Date -Format 'yyyyMMddTHHmmssZ')"
git tag -a $TagName -m "Yberion v2.1 initial repository sync" | Out-Null
git push origin $TagName 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Tag created and pushed: $TagName" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Tag creation skipped (may require additional permissions)" -ForegroundColor Yellow
}

Pop-Location

# Summary
Write-Host ""
Write-Host "[Yberion] ✓ Repository initialization complete!" -ForegroundColor Green
Write-Host "[Yberion] Verify at: $($GitRemoteUrl -replace '.git$', '')" -ForegroundColor Cyan
Write-Host ""
