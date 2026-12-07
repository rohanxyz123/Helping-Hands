with attendance as (
    select distinct
        visit_id,
        carer_id,
        scheduled_start,
        check_in,
        check_out
    from visits
    where status = 'Completed'
),

attendance_with_branch as (
    select
        a.*,
        h.branch
    from attendance a
    left join carer_branch_history h
        on a.carer_id = h.carer_id
        and to_date(a.scheduled_start) >= h.valid_from
        and (
            h.valid_to is null
            or to_date(a.scheduled_start) <= h.valid_to
        )
),

visit_metrics as (
    select
        visit_id,
        min(branch) as branch,
        min(scheduled_start) as scheduled_start,
        min(check_in) as first_check_in,
        min(case when check_out >= check_in then check_in end)
            as first_check_in_with_checkout,
        max(case when check_out >= check_in then check_out end)
            as last_valid_checkout
    from attendance_with_branch
    group by visit_id
    having count(distinct branch) = 1
        and count(branch) = count(*)
)

select
    branch,
    dateadd(
        day, 1 - dayofweekiso(scheduled_start), to_date(scheduled_start)
    ) as week_start,
    sum(datediff(
        second, first_check_in_with_checkout, last_valid_checkout
    )) / 3600.0 as hours_delivered,
    100.0 * avg(
        case
            when first_check_in is null then null
            when first_check_in <= dateadd(minute, 15, scheduled_start) then 1
            else 0
        end
    ) as pct_visits_on_time
from visit_metrics
group by branch, week_start
order by week_start, branch;