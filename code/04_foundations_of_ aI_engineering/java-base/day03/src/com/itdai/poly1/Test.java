package com.itdai.poly1;

public class Test {
    public static void main(String[] args) {

        Animal a = new Cat("小花", 2);
        a.eat();
        Animal d = new Dog("小黑", 3);
        d.eat();

        System.out.println(a);
        System.out.println(d);

    }
}
