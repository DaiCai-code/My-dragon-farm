package com.itdai.extendsdemo.demo5;

public class Test {
    public static void main(String[] args) {
        Coder coder = new Coder("张三", 1001, 5000);
        coder.work();
        Manager manager = new Manager("李四", 1002, 8000, 2000);
        manager.work();
    }
}
