package com.itdai.abstract2;

public class GoldCard extends Card {

    public GoldCard(){
    }

    public GoldCard(String ownerName, double balance){
//        if(balance >= 10000){
//            setBalance(balance);
//            setOwnerName(ownerName);
////            super(ownerName, balance);
//        }else{
//            System.out.println("金卡会员初始余额不能小于10000");
//        }
        super(ownerName, balance);
    }

    @Override
    public void pay(double money){ //1000 * 0.8  = 800
        double paid = money * 0.8;//800
        if(paid <= getBalance()){
            setBalance(getBalance() - paid);
            System.out.println("尊贵的金卡会员，您本次消费："+money+"，优惠后："+paid+"，余额为："+ getBalance());
        }else{
            System.out.println("尊贵的金卡会员,您的余额不足，请及时充值");
        }
    }
}
