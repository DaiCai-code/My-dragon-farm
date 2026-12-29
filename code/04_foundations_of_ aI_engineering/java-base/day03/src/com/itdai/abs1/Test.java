package com.itdai.abs1;

public class Test {
    public static void main(String[] args) {
//        Card card = new GoldCard("mjj", 10000);
//        card.pay(800);
//
//        Card card2 = new SilverGod("ls", 8000);
//        card2.pay(200);
        payTest(new GoldCard("mjj", 10000), 800);
        payTest(new SilverGod("ls", 8000), 200);

    }

    public static void payTest(Card card,double money){
        card.pay(money);
    }
}
