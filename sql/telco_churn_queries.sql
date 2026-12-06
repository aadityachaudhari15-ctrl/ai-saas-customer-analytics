-- Query 1: First 5 customers
select* from customers limit 5;

-- Query 2: Total Customers
select count(*) as total_customers
from customers;

-- Query 3: Churned customers
select count(*) as churned_customers
from customers
where churn='Yes';

-- Query 4: Churn rate by contract type
select contract, count(*) as total_customers,sum(Churn = 'Yes') as churned_customers,
 round(sum(Churn = 'Yes') / count(*) * 100, 2) as churn_rate
 from customers
 group by contract
 order by churn_rate desc;
 
 -- Query 5: Average tenure and monthly charges by churn
 select churn,count(*) as customers,round(avg(tenure), 2) as avg_tenure,
round(avg(MonthlyCharges), 2) as avg_monthly_charges
from customers
group by churn;

-- Query 6: Churn rate by payment method
select PaymentMethod,count(*) as total_customers,
sum(Churn = 'Yes') as churned_customers,round(sum(Churn = 'Yes') / count(*) * 100, 2) as churn_rate
from customers
group by PaymentMethod
order by churn_rate desc;

-- Query 7: High-risk segment
select count(*) as customers,sum(Churn='Yes') as churned_customers,round(sum(churn='Yes') / count(*) * 100,2) as churn_rate
from customers
where contract='Month-to-month'
and PaymentMethod='Electronic check'
and tenure <=12;

-- Query 8: Churn rate by tenure segment
select case when tenure <= 12 then '1. New (0-12 months)' when tenure <=36 then '2. Mid (13-36 months)'
else '3.Loyal (37+ months)'
end as tenure_segment,
count(*) as customers,
sum(Churn = 'Yes') as churned_customers,
round(sum(Churn = 'Yes') / count(*) * 100,2) as churn_rate
from customers
group by tenure_segment
order by tenure_segment;

-- Query 9: Churn rate by internet service
select InternetService,count(*) as customers,sum(Churn = 'Yes') as churned_customers,
round(sum(Churn = 'Yes') / count(*) * 100, 2) as churn_rate
from customers
group by InternetService
order by churn_rate desc;


-- Query 10a: Create contract reference table
-- Query 10a: Create contract reference table
create table contract_info (
    Contract varchar(50),
    contract_months int
);

insert into contract_info values
('Month-to-month', 1),
('One year', 12),
('Two year', 24);

select * from contract_info;

-- Query 11: JOIN customers with contract_info
select c.Contract,i.contract_months,count(*) as customers,sum(c.Churn = 'Yes') as churned_customers,
round(sum(c.Churn = 'Yes') / count(*) * 100, 2) as churn_rate
from customers c
join contract_info i
on c.Contract = i.Contract
group by c.Contract, i.contract_months
order by i.contract_months;