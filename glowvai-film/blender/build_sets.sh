#!/bin/bash
# renders every set, two at a time
printf '%s\n' "lift.py in" "lift.py door" "lockers.py x" "street.py x" "shop.py x" | xargs -P2 -L1 bash -c 'python3 $0 $1 > log_$0_$1.log 2>&1'
