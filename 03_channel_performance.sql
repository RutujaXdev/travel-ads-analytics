drop view if exists channel_performance;

create view channel_performance as
select c.channel,
       sum(c.spend)::numeric as spend,
       sum(c.bookings) as bookings,
       round(sum(c.clicks)::numeric / sum(c.impressions) * 100, 2) as ctr_pct,
       round(sum(c.spend)::numeric / sum(c.clicks), 2) as cpc,
       round(sum(c.bookings)::numeric / sum(c.clicks) * 100, 2) as cvr_pct,
       round(sum(c.spend)::numeric / sum(c.bookings), 2) as cpa,
       round(sum(c.bookings * m.avg_booking_value * m.commission_rate)::numeric) as revenue_booked,
       round(sum(c.bookings * m.avg_booking_value * m.commission_rate * (1 - m.value_lost_share))::numeric) as revenue_kept,
       round((sum(c.bookings * m.avg_booking_value * m.commission_rate) / sum(c.spend))::numeric, 2) as roas,
       round((sum(c.bookings * m.avg_booking_value * m.commission_rate * (1 - m.value_lost_share)) / sum(c.spend))::numeric, 2) as adj_roas
from campaign_daily c
join channel_map m using (channel)
group by c.channel;

select * from channel_performance order by adj_roas desc;
