package com.itdai.fastcreateclass;

public class Demo01 {
    public static void main(String[] args) {
        interfaceA A = new interfaceA() {
            @Override
            public void methodA() {
                System.out.println("这是 methodA");
            }

            @Override
            public void methodB(){
                System.out.println("这是 methodB");
            }
        };
        A.methodA();
        A.methodB();

        ClassA A1 = new ClassA() {
            @Override
            public void showA() {
                System.out.println("6");
            }
        };
        A1.showA();
    }
}
