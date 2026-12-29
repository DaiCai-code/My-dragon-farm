package com.itdai.extendsdemo.demo1;

public class ExtendsDemo {
    public static void main(String[] args) {
        Zi zi = new Zi();

        System.out.println(zi.getFuMoney());

        zi.setFuMoney(300000);

        System.out.println(zi.getFuMoney());

        System.out.println(zi.fuNum);
    }
}
