# Pennaappbac Weekly Agentic Loop

## Loop Purpose
Weekly operational workflow for restaurant management using Pennaapp skills. Runs once per week (typically Sunday/Monday after service).

## Loop Trigger
- **Time**: Sunday 20:00 or Monday 08:00
- **Manual**: "Start weekly loop" in UI
- **Automatic**: Scheduler after daily loop completes 7 cycles

## Loop Phases

### PHASE 1: KPI Review & Analysis (0-30 min)
- [ ] **Daily Sales Aggregation**
  - Sum 7 days of sales data from Finance skill
  - Compare vs same period previous week/previous year
  - Identify top 3 performing dishes, bottom 3
  - Output: `weekly_sales_analysis.json`

- [ ] **Inventory Variance Analysis**
  - Compare actual usage vs projected usage from Inventory skill
  - Calculate waste percentage per category (food/beverage/wine)
  - Identify 3 items with highest variance
  - Output: `weekly_inventory_variance.json`

- [ ] **Token Economy Performance**
  - Sum token earnings over 7 days per team member
  - Identify top 3 token earners
  - Check if monthly thresholds reached (40/50 token targets)
  - Output: `weekly_token_performance.json`

### PHASE 2: Turnazioni & Personnel (30-60 min)
- [ ] **Generate Next Week Turnazioni**
  - Execute HR Back skill with 2 options:
    * Soluzione A: 33% incidenza costo personale
    * Soluzione B: 36% incidenza costo personale
  - Compare predicted vs actual revenue to decide which solution
  - Consider upcoming holidays, special events
  - Output: `next_week_turnazioni_{A|B}.json`

- [ ] **Staff Performance Review**
  - Review individual performance metrics
  - Update potenzialità votate 1-10 based on recent behavior
  - Identify training needs or recognition opportunities
  - Update bonus calculations for month

- [ ] **Ferie & Permessi Status**
  - Calculate remaining ferie per ciascun dipendente
  - Flag anyone with < 5 giorni residui (risk of burnout)
  - Plan coverage for known absences next week
  - Output: `staff_ferie_status.json`

### PHASE 3: Menu & Inventory Planning (60-90 min)
- [ ] **Menu Seasonal Check**
  - Check if date triggers seasonal change (1 Sept, 1 Mar, 1 June, 1 Dec)
  - If yes: Execute Menu Seasonal Creator skill
  - Generate new seasonal menu replacing old
  - Update prezzi automatically from Food Cost Calculator
  - Output: `new_seasonal_menu_{season}.json`

- [ ] **Weekly Inventory Ordering**
  - Generate purchase orders based on:
    * Current stock levels
    * Projected consumption for next week
    * Consider any special events/promotions
    * Account for DDT expected delivery dates
  - Prioritize orders by urgency (critical items first)
  - Output: `weekly_purchase_orders.json`

- [ ] **Pricing Strategy Review**
  - Review margin per piatto vs cost changes
  - Decide if any menu prices need adjustment
  - Flag items for A/B testing price points
  - Output: `pricing_review_recommendations.json`

### PHASE 4: Strategy & Reporting (90-120 min)
- [ ] **Monthly Dashboard Preparation**
  - Aggregate KPI data for month-to-date
  - Create visual charts for management
  - Highlight achievements and concerns
  - Output: `monthly_dashboard_preview.json`

- [ ] **Budget vs Actual Analysis**
  - Compare actual spending/revenue vs budgeted amounts
  - Variance analysis per category (food cost %, labor %, overhead)
  - Identify areas over/under budget
  - Output: `budget_variance_analysis.json`

- [ ] **Next Month Planning**
  - Set targets for next month (revenue, cost %, new menu items)
  - Plan marketing campaigns or promotions
  - Schedule key events or seasonal changes
  - Output: `next_month_plan.json`

## Loop Outcomes Success Criteria
- ✅ Next week turnazioni generated 48h before week starts
- ✅ Inventory orders placed 72h before week starts
- ✅ Seasonal menu change automatic on correct date
- ✅ Token thresholds tracked and reported
- ✅ Budget variance identified and addressed
- ✅ Staff ferie planned and coverage arranged

## Escalation Triggers
- ❌ Turnazioni not generated 24h before week → Manual mode activated
- ❌ Inventory variance > 30% → Schedule immediate stocktake
- ❌ Token budget overspend > 25% → Emergency team meeting
- ❌ Budget variance > 15% by mid-month → Mid-month review meeting
- ❌ System failures across multiple phases → Weekly manual override

## Loop Execution Order (Critical)
1. **KPI Aggregation First** (need data for decisions)
2. **Turnazioni Generation** (affects staff scheduling)
3. **Inventory Orders** (need to place before week starts)
4. **Menu Seasonal Check** (date-dependent, time-sensitive)
5. **Strategy & Reporting** (uses all above data)

## Rollback Procedure
If loop fails at any phase:
1. Log error with phase, error message, and data state
2. Preserve current state - do not overwrite existing turnazioni/orders
3. Generate fallback options (manual turnazioni from last known good week)
4. Notify relevant managers of delays/changes
5. Resume loop next week (not retroactive - data windows specific)

## Integration Points
- **HR Back**: Provide data for turnazioni, ferie, performance review
- **Inventory & Procurement**: Consumption data, current stock levels, supplier lead times
- **Finance**: Revenue data, budget amounts, cost calculations
- **Menu Seasonal**: Date triggers, current seasonal menu status
- **Daily Loop Output**: Aggregated data from 7 daily loops
- **POS System**: Weekly sales summaries, inventory adjustments
- **Email/Reporting**: Distribute weekly reports to stakeholders

## Weekly Outcomes Checklist
- [ ] Turnazioni next week generated and published
- [ ] Inventory purchase orders placed or justified for delay
- [ ] Seasonal menu updated if date threshold met
- [ ] Token economy status reviewed, thresholds noted
- [ ] Budget variance analyzed, actions identified
- [ ] Staff ferie/residui calcolati, coperture pianificate
- [ ] Management summary report distributed