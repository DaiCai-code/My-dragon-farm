package com.itdai.extendsdemo.demo5;

public class Manager extends Employee{
    private int bonus;

    @Override
    public void work() {
        //输出管理员的全部信息
        System.out.println("项目经理" + "姓名：" + getName() + ",工号：" + getId() + ",工资：" + getSalary() + ",奖金：" + bonus);
    }

    public int getB0nus() {
        return bonus;
    }

    public void setB0nus(int bonus) {
        this.bonus = bonus;
    }

    public Manager() {
    }

    public Manager(int bonus) {
        this.bonus = bonus;
    }

    public Manager(String name, int id, int salary, int bonus) {
        super(name, id, salary);
        this.bonus = bonus;
    }

}
