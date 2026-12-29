package com.itdai.abstract2;

public class Demo01 {
    public static void main(String[] args) {

        payTest(new GoldCard("梅老师",10000000));
        payTest(new SilverCard("栾老师",8000));
    }


    public static void payTest(Card card){
        card.pay(100);
    }
}
