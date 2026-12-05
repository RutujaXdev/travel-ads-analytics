drop table if exists ab_summary;

create table ab_summary as
select * from (values ('ad', 564577, 14423), ('psa', 23524, 420)) as t(test_group, users, conversions);
