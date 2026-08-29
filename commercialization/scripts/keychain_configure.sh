#!/bin/zsh
set -euo pipefail

account="${ACADEMIC_SKILL_KEYCHAIN_ACCOUNT:-academic-research-skills}"
kind="${1:-}"

case "$kind" in
  community) service="skillhub.cn.community-publisher" ;;
  skillpay) service="skillhub.cn.skillpay-service" ;;
  merchant) service="skillhub.cn.merchant-metadata" ;;
  *) print -u2 "usage: $0 community|skillpay|merchant"; exit 2 ;;
esac

print "Enter the rotated value in the macOS secure prompt for: $service"
security add-generic-password -U -a "$account" -s "$service" -l "Academic Research Skills — $kind" -T "" -w
print "Stored Keychain item metadata for $service (secret not displayed)."
