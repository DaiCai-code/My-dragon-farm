package com.itdai.interface3;

public interface InterfaceA {

    void methodA();

//    void methodB();

    public default void show(){
        System.out.println("show 方法");
    }
//
    public static void show2(){
        System.out.println("show2 方法");
    }

    private void show3(){
        System.out.println("show3 方法");
    }
}
