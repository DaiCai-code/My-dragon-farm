package com.itcast.loop;

public class InfiniteLoop {
    public static void main(String[] args) {
        int count = 0;
        while (true){
            count ++;
            if (count % 2 == 0) {
                System.out.println(count);
            }
            if (count == 100){
                break;
            }
        }

//        for (;;){
//            count ++;
//            if (count % 2 == 0) {
//                System.out.println(count);
//            }
//            if (count == 100){
//                break;
//            }
//        }
    }

}
