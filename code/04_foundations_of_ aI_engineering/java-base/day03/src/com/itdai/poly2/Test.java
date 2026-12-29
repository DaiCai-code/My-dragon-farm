package com.itdai.poly2;

public class Test {
    public static void main(String[] args) {
        makeJuice(new Apple());
        makeJuice(new Orange());
//        makeJuice(new WaterMelon());  没有继承Fruit类，不能调用makeJuice方法，编译时错误

    }

    public static void makeJuice(Fruit fruit) {
        System.out.println("=".repeat(30));
        System.out.println("get some water");
        fruit.getJuice();
        System.out.println("get some sugar");
        System.out.println("get some ice");
        System.out.println("well done!");
    }
}
