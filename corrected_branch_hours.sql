select
    h.branch,
    sum(datediff('minute', v.check_in, v.check_out)) / 60.0
        as hours_delivered
from visits v
join carer_branch_history h
    on v.carer_id = h.carer_id
    and to_date(v.scheduled_start) >= h.valid_from
    and (
        h.valid_to is null
        or to_date(v.scheduled_start) <= h.valid_to
    )
group by h.branch
order by h.branch;