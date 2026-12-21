using Godot;

public class PlayerCombat
{
    private readonly Player _player;

    private const float AttackRange = 150f;
    private const int AttackDamage = 25;


    public PlayerCombat(Player player)
    {
        _player = player;
    }

    public void RequestGestureAttack()
    {
        // Smash attack (only works while in air)
        if (!_player.IsOnFloor())
        {
            _player.AnimatedSprite.Play("attack");

            foreach (Node node in _player.GetTree().GetNodesInGroup("enemies"))
            {
                if (node is Node2D enemy &&
                    _player.GlobalPosition.DistanceTo(enemy.GlobalPosition) <= AttackRange)
                {
                    enemy.Call("TakeDamage", AttackDamage);
                }
            }

            _player.Velocity = new Vector2(_player.Velocity.X, _player.Velocity.Y + 100); // Increase fall speed
        }
    }

    public void PhysicsProcess(double delta)
    {

        if (Input.IsActionJustPressed("attack"))
        {
            RequestGestureAttack();
        }
    }
}