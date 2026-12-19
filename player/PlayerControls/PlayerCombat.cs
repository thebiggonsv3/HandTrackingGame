using Godot;

public class PlayerCombat
{
    /* New Redesign: 
    - Smash to attack (Like Mario)
	    - Means deprecating current attack system (Fist will be changed to smash attack)
	    - Smashing lets player fall faster (Maybe also have player jump higher?)
	    - Only works while in air
    - Under any other circumstances, if game does not register you smashing, you take damage
	    - For ranged attacks, goal is to dodge (So smash and shit could be useful)
    */
    private readonly Player _player;

    private const float AttackRange = 150f;
    private const int AttackDamage = 25;

    // COMMENTED OUT CODE TO BE DEPRECATED UNLESS OTHERWISE DETERMINED
    // private const float AttackCooldown = 0.5f;

    // private float _attackCooldown;

    public PlayerCombat(Player player)
    {
        _player = player;
    }

    public void RequestGestureAttack()
    {
        // GD.PrintErr($"PlayerCombat.RequestGestureAttack: called, cooldown={_attackCooldown}");
        // if (_attackCooldown <= 0)
        // {
        // _player.AnimatedSprite.Play("attack");

        // foreach (Node node in _player.GetTree().GetNodesInGroup("enemies"))
        // {
        //     if (node is Node2D enemy &&
        //         _player.GlobalPosition.DistanceTo(enemy.GlobalPosition) <= AttackRange)
        //     {
        //         enemy.Call("TakeDamage", AttackDamage);
        //     }
        // }

        // _attackCooldown = AttackCooldown;
        // }

        // Play attack animation and check for collisions with enemies
        _player.AnimatedSprite.Play("attack");

        // Smash attack (only works while in air)
        if (!_player.IsOnFloor())
        {
            _player.Velocity = new Vector2(_player.Velocity.X, _player.Velocity.Y + 100); // Increase fall speed
        }

        foreach (Node node in _player.GetTree().GetNodesInGroup("enemies"))
        {
            if (node is Node2D enemy &&
                _player.GlobalPosition.DistanceTo(enemy.GlobalPosition) <= AttackRange)
            {
                enemy.Call("TakeDamage", AttackDamage);
            }
        }
    }

    public void PhysicsProcess(double delta)
    {
        // _attackCooldown -= (float)delta;

        if (Input.IsActionJustPressed("attack"))
        {
            RequestGestureAttack();
        }
    }
}