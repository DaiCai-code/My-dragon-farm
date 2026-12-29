package com.itdai.abstract2;

public class SilverCard extends Card {


    public SilverCard() {
    }

    public SilverCard(String ownerName, double balance) {
        super(ownerName, balance);
    }


    @Override
    public void pay(double money){ //100 * 0.85
        double paid = money * 0.85;
        if(paid <= getBalance()){
            setBalance(getBalance() - paid);
            System.out.println("尊贵的银卡会员，您本次消费："+money+"，优惠后："+paid+"，余额为："+ getBalance());
        }else{
            System.out.println("尊贵的银卡会员,您的余额不足，请及时充值");
        }
    }
}
