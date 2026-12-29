package com.itdai.extendsdemo.demo5;

public class Coder extends Employee{

    public void work() {
        //输出程序员的全部信息
        System.out.println("程序员" + "姓名：" + getName() + ",工号：" + getId() + ",工资：" + getSalary());
    }

    public Coder() {
    }

    public Coder(String name, int id, int salary) {
        super(name, id, salary);
    }
}
