package demo;
import org.springframework.web.bind.annotation.GetMapping;
import demo.Ledger;
class Accounts {
    @GetMapping("/balances")
    public int balance() { return 0; }
}
