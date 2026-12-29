package com.itdai.extendsdemo.demo1;

public class Fu {
    int fuNum = 1000;
    private int fuMoney = 10000000;

    public void showFu() {
        System.out.println("父类方法");
    }

    public void setFuMoney(int fuMoney) {
        this.fuMoney = fuMoney;
    }

    public int getFuMoney() {
        return fuMoney;
    }

}
