# 3-Tier AWS Project — Deployment Guide
### Employee Directory App (Python Flask + MySQL RDS)

Idhu un resume la already mention pண்ணிருக்கற architecture (VPC, ALB, ASG, RDS Multi-AZ)
ku match aagura real project. Steps follow pண்ணி, un own AWS account (Mumbai / ap-south-1)
la deploy pண்ணு. Muடிச்சதுக்கு aprm nee interview la, LinkedIn la confidently explain pண்ணலாம்
— coz nee dhan ovvoru resource ஐயும் create pண்ணி run pண்ணிருப்பே.

Time estimate: ~1.5–2 hours (mostly Terraform apply wait time + RDS boot time).

---

## STEP 0 — Prerequisites (10 mins)

1. AWS account with admin access (nee already login aayிருக்க screenshot la).
2. Install on your local machine (Windows):
   - **Terraform**: https://developer.hashicorp.com/terraform/install
   - **AWS CLI**: https://aws.amazon.com/cli/
3. Configure AWS CLI:
   ```
   aws configure
   ```
   - Enter Access Key, Secret Key (IAM user la irundhu generate pண்ணு)
   - Region: `ap-south-1`

4. Create an EC2 Key Pair (for SSH, though we use SSM mostly):
   - EC2 Console → Key Pairs → Create key pair → name it `emp-directory-key`

---

## STEP 1 — Review the Terraform files (10 mins)

Folder structure:
```
terraform/
  vpc.tf              -> VPC, subnets, IGW, NAT Gateway, route tables
  security_groups.tf  -> 3 SGs (ALB, App tier, DB tier) - least privilege
  rds.tf               -> RDS MySQL (DB tier, private subnet)
  iam.tf               -> IAM role for EC2 (SSM + CloudWatch access only)
  asg_alb.tf           -> Launch Template, Auto Scaling Group, ALB, Target Group
  user_data.sh.tpl     -> Boot script that installs Python + sets up the app service
  variables.tf         -> Configurable inputs
  outputs.tf           -> Prints ALB URL + RDS endpoint after deploy
```

**Open `terraform.tfvars`** (create this file yourself, don't commit it to git):
```hcl
db_password   = "YourStrongPassword123!"
key_pair_name = "emp-directory-key"
```

---

## STEP 2 — Deploy the infrastructure (20-30 mins)

```bash
cd terraform
terraform init
terraform plan     # review what will be created
terraform apply    # type 'yes' when prompted
```

This creates (in order): VPC → subnets → NAT Gateway → Security Groups →
RDS MySQL instance (~10 mins to boot) → IAM role → Launch Template → ALB → Auto Scaling Group.

At the end, Terraform prints:
```
alb_dns_name = "emp-directory-alb-xxxxxxx.ap-south-1.elb.amazonaws.com"
rds_endpoint = "emp-directory-db.xxxxx.ap-south-1.rds.amazonaws.com"
```

**Save these values** — you'll need them next.

---

## STEP 3 — Deploy the app code to EC2 instances (20 mins)

The EC2 instances boot up empty (user_data only prepares the service, doesn't have app code yet).
Two ways to get `app.py` + `templates/` onto them:

### Option A (fast, good for a demo project): Use SSM Session Manager
No SSH keys/ports needed — this is more secure and matches "IAM roles + Session Manager" best practice.

1. Go to **EC2 → Instances** → pick one of the 2 running instances → click **Connect** → **Session Manager** → **Connect**.
2. Inside the session:
   ```bash
   sudo -i
   cd /opt/app
   ```
3. Upload your `app.py`, `requirements.txt`, `templates/index.html` — easiest way: push them to a
   private S3 bucket first from your laptop, then pull down inside the session:
   ```bash
   # from your laptop:
   aws s3 mb s3://emp-directory-code-<yourname>
   aws s3 cp app/ s3://emp-directory-code-<yourname>/app/ --recursive

   # inside the EC2 session:
   aws s3 cp s3://emp-directory-code-<yourname>/app/ /opt/app/ --recursive
   pip3 install -r /opt/app/requirements.txt
   systemctl start empapp
   systemctl status empapp   # should show "active (running)"
   ```
4. Repeat for the 2nd instance (or better — bake this into a custom AMI later so new
   instances auto-scale with the code already on them — mention this as a "next step" in interviews,
   it shows you understand immutable infrastructure).

### Option B (simplest for now): SSH directly
If you opened port 22 in `app_sg` temporarily (only from your IP, not 0.0.0.0/0):
```bash
scp -i emp-directory-key.pem -r app/* ec2-user@<instance-private-ip-via-bastion>:/opt/app/
```
(Requires a bastion host since app tier is in a private subnet — Option A avoids this complexity.)

---

## STEP 4 — Test it (5 mins)

Open in browser:
```
http://<alb_dns_name>
```
You should see the Employee Directory UI. Add a record, refresh, confirm it persists
(proves the DB tier connection works end-to-end).

Health check: `http://<alb_dns_name>/health` should return `{"status": "ok", "db": "connected"}`.

---

## STEP 5 — Verify the architecture (for your own understanding + interview prep)

Go check each of these in the AWS Console so you can **explain what you built**, not just that it works:

| Check | Where |
|---|---|
| VPC with public + private subnets across 2 AZs | VPC Console |
| ALB routing to 2 healthy targets | EC2 → Target Groups |
| ASG scaling policy (target 60% CPU) | EC2 → Auto Scaling Groups |
| RDS in private subnet, not publicly accessible | RDS Console → Connectivity |
| Security Groups: DB only allows 3306 from App SG | VPC → Security Groups |
| IAM role attached to EC2 has only SSM + CloudWatch, nothing else | IAM → Roles |

Be ready to explain **why** each design choice was made (this is what HR/interviewer actually
probes — not just "it works").

---

## STEP 6 — Cost control (important!)

This project uses billable resources (NAT Gateway ~$0.045/hr, RDS, ALB, EC2).
**When you're done demoing / recording for LinkedIn, tear it down:**
```bash
terraform destroy
```
Don't leave it running — NAT Gateway + RDS alone can cost $30-50/month if left on.

---

## STEP 7 — LinkedIn post (after it's working)

Take screenshots of:
1. The working app in browser
2. VPC resource map (VPC Console → Resource Map)
3. Terraform apply output showing resources created
4. Architecture diagram (see below)

Post honestly: describe what you built, the architecture, and what you learned —
this reads far stronger to HR/recruiters than a generic project description, because
you can back it up with specifics when asked.
