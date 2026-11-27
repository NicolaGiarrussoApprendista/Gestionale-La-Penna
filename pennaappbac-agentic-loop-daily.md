# Pennaappbac Daily Agentic Loop

## Loop Purpose
Automated daily workflow for restaurant operations using all Pennaapp skills. Runs once per day (ideally at closing/opening).

## Loop Trigger
- **Time**: 23:00 (end of service) or 06:00 (opening prep)
- **Manual**: "Start daily loop" button in UI
- **Automatic**: System scheduler (cron job)

## Loop Phases

### PHASE 1: Data Ingestion (0-15 min)
- [ ] **Inventory Status Check**
  - Query Inventory & Procurement skill
  - Compare actual vs expected consumption
  - Flag items below 20% of minimum stock
  - Output: `inventory_status_report.json`

- [ ] **Sales Data Ingestion**
  - Pull POS data (revenue, items sold, waste)
  - Integrate with Finance skill metrics
  - Output: `sales_daily_report.json`

- [ ] **Staff Presence Check**
  - Query HR Back skill for today's turnos
  - Verify check-in/out status
  - Output: `staff_attendance.json`

### PHASE 2: Automated Processing (15-45 min)
- [ ] **Daily Menus Generation**
  - Execute Daily Menus Generator skill
  - Generate 3 menu types: macellaio, pescatore, chef contadino
  - Link Food Cost Calculator for current pricing
  - Output: `daily_menus_{date}.json`

- [ ] **F&B Pairing & Token Economy**
  - Execute Food & Beverage Pairing skill
  - Select vino del giorno from Wine Cellar Manager
  - Calculate token budget for squad
  - Assign pairing suggestions to each menu item
  - Output: `pairing_daily_{date}.json`

- [ ] **Price Updates from DDT**
  - Check for new DDT photos loaded today
  - Execute Food Cost Excel Link skill
  - Auto-update purchase prices if new DDT dated today
  - Overwrite same-date files per rule
  - Output: `price_updates_{date}.json`

### PHASE 3: Output Distribution (45-60 min)
- [ ] **Dashboard Updates**
  - Push inventory status to dashboard
  - Update daily menus on POS and digital displays
  - Refresh F&B pairing suggestions for sala team

- [ ] **Team Notifications**
  - Send briefing summary to chef/kitchen team
  - Notify sala staff of vino del giorno and token rules
  - Alert manager if scorta bassa items need ordering

- [ ] **Report Generation**
  - Generate daily summary report
  - Save to cloud storage / database
  - Format for management review

## Loop Outcomes Success Criteria
- ✅ Daily menus generated 30 min before opening
- ✅ Price updates applied from any new DDT
- ✅ Token budget distributed and tracked
- ✅ Low stock alerts generated for purchasing
- ✅ Summary report ready for manager review by 01:00

## Escalation Triggers
- ❌ No DDT loaded for 3+ days → Alert purchasing manager
- ❌ Inventory variance > 20% → Schedule stocktake
- ❌ Token budget overspend > 15% → Review team performance
- ❌ System failure → Manual override mode

## Loop Execution Order (Critical)
1. **Sales & Inventory First** (need data before generating menus)
2. **Price Updates** (affect menu pricing)
3. **Menus Generation** (uses updated prices)
4. **Pairing & Tokens** (supports service execution)
5. **Notifications & Reports** (disseminate results)

## Rollback Procedure
If loop fails at any phase:
1. Log error with phase and error message
2. Continue to next phase with last-known-good data
3. Manual override flags set in system
4. Notify developer on call with error details
5. Resume loop next day (not retroactive)

## Integration Points
- **POS System**: Receive daily menus, pricing, low stock alerts
- **HR Back**: Provide attendance data, next week turnazione prep
- **Finance**: Input daily revenue, cost calculations
- **Wine Cellar**: Refresh vino del giorno selection
- **Email/SMS**: Send notifications to team members