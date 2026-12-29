package com.itdai.extendsdemo.demo6;

public class StaticTest {
    public static void main(String[] args) {
        ChinesePerson cp = new ChinesePerson();
        ChinesePerson cp2 = new ChinesePerson();
        ChinesePerson cp3 = new ChinesePerson("张三",18);
        ChinesePerson cp4 = new ChinesePerson();
        ChinesePerson cp5 = new ChinesePerson();

        System.out.println(ChinesePerson.country);
        System.out.println(cp.country);
        System.out.println(cp2.country);
        System.out.println(cp5.country);
    }
}
