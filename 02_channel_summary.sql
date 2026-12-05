select market_segment, distribution_channel,
       count(*) as bookings,
       round(avg(is_canceled)::numeric, 3) as cancel_rate,
       round(sum(booking_value)) as gross_value,
       round(sum(booking_value) filter (where is_canceled = 0)) as kept_value,
       round(100 * (1 - sum(booking_value) filter (where is_canceled = 0) / sum(booking_value))::numeric, 1) as value_lost_pct
from bookings_clean
group by 1, 2
order by bookings desc;
