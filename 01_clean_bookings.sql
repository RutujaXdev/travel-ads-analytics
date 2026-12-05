alter table bookings_raw
alter column is_canceled type int
using (case when is_canceled = 'yes' then 1 else 0 end);

drop table if exists bookings_clean;

create table bookings_clean as
select *,
       stays_in_weekend_nights + stays_in_week_nights as total_nights,
       round((adr * (stays_in_weekend_nights + stays_in_week_nights))::numeric, 2) as booking_value
from bookings_raw
where adr >= 0 and adr < 1000;
